"""Controller-side verification of an isolated writer snapshot against escrow.

Only after the workers exit. Reads neither targets nor model parameters. The
returned digest must be pinned by the controller outside the writer's reach.
"""
from hashlib import sha256
import random
from math import isfinite
from dataclasses import asdict

from concept_drift_ids.cd_control_plane import (
    canonical_sha256, row_ids_sha256, SYSTEM_A_MONITOR_THRESHOLDS,
    ADAPTATION_SHUFFLE_SEED_BASE, NeuralUpdateConfig,
    ONLINE_RESERVOIR_SEED, PRIMARY_ONLINE_RESERVOIR_CAPACITY, REPLAY_SAMPLE_SEED_BASE,
)
from concept_drift_ids.cd_evidence import records_sha256, validate_event
from concept_drift_ids.cd_shared_runner import ControlPlaneConfig, verify_shared_trajectory
from concept_drift_ids.stage10a_privileged_escrow import (
    HEX64, LATENCY, LOG_NAME, ROWS, SCHEMA, TOKEN, _canonical, _check_prediction,
    _folder, _regular,
)
from tools.stage10.stage10a_checkpoint_byte_gate import EXPECTED
from tools.stage10.stage10a_host_inputs import check_child_bytes

STREAMS = ("predictions", "label_schedule", "detector_observations", "events",
           "replay_transactions", "checkpoint_chain")


def _journal(stream, predictions, binding, run_id):
    """Reconstruct every expected byte including the exact terminal record."""
    seed, attempt = binding["seed"], binding["attempt"]
    labels = binding["private_labels_sha256"]
    prev = sha256(_canonical(dict(attempt_id=attempt, seed=seed, labels_sha256=labels,
                                 schema=SCHEMA))).hexdigest()

    def consume(**fields):
        nonlocal prev
        payload = dict(fields, previous_event_sha256=prev)
        prev = sha256(_canonical(payload)).hexdigest()
        expected = _canonical(dict(payload, event_sha256=prev))
        if stream.read(len(expected)) != expected:
            raise ValueError(f"Escrow mismatch at {fields['event']}")

    if len(predictions) != ROWS:
        raise ValueError("Incomplete prediction stream")
    for i, prediction in enumerate(predictions):
        row = dict(prediction)
        if row.pop("logical_clock") != i:
            raise ValueError("Prediction clock mismatch")
        request = dict(schema=SCHEMA, attempt_id=attempt, seed=seed, run_id=run_id, **row)
        _check_prediction(request, attempt_id=attempt, run_id=run_id, seed=seed, clock=i)
        consume(event="prediction", **request)
        if i >= LATENCY:
            consume(event="label_grant", logical_clock=i, origin_index=i-LATENCY,
                    private_labels_sha256=labels)
    consume(event="complete", rows=ROWS, matured=ROWS-LATENCY, right_censored=LATENCY)
    if stream.read(1):
        raise ValueError("Trailing escrow data")
    return prev


def verify_update_policy(seed, tx):
    config = NeuralUpdateConfig()
    event = tx["event_id"]
    if (type(seed) is not int or seed not in range(5)
            or type(event) is not int or event < 1
            or type(tx.get("shuffle_seed")) is not int
            or tx["shuffle_seed"] != ADAPTATION_SHUFFLE_SEED_BASE + 1000 * seed + event
            or tx.get("neural_update") != asdict(config)
            or len(tx["epoch_losses"]) != config.epochs
            or any(type(v) is not float or not isfinite(v) or v < 0 for v in tx["epoch_losses"])):
        raise ValueError("Invalid neural update settings, shuffle seed or epoch losses")


def _transactions(t, anchor_ids):
    chain = t.checkpoint_chain
    if len(chain) != len(t.replay_transactions) + 1:
        raise ValueError("Unmatched checkpoint and replay counts")
    anchors = set(anchor_ids)
    if len(anchors) != 10000 or len(anchor_ids) != 10000:
        raise ValueError("Invalid frozen anchor population")
    origins = {p["row_id"]: i for i, p in enumerate(t.predictions)}
    if anchors.intersection(origins):
        raise ValueError("Anchor overlaps stream")
    reservoir = []
    seen = 0
    sampling = random.Random(ONLINE_RESERVOIR_SEED)
    for parent, child, tx in zip(chain, chain[1:], t.replay_transactions):
        verify_update_policy(t.seed, tx)
        clock = tx["action_clock"]
        current, replay = tx["current_row_ids"], tx["replay_row_ids"]
        payload = {k: tx[k] for k in (
            "event_id", "action_clock", "parent_checkpoint_sha256", "current_row_ids",
            "current_row_ids_sha256", "replay_row_ids", "replay_row_ids_sha256",
            "reservoir_identity_sha256")}
        if (canonical_sha256(payload) != tx["evidence_sha256"]
                or child["evidence_sha256"] != tx["evidence_sha256"]
                or parent["checkpoint_file_sha256"] != tx["parent_checkpoint_sha256"]
                or child["checkpoint_file_sha256"] != tx["child_checkpoint_sha256"]
                or child["child_state_sha256"] != tx["child_state_sha256"]
                or child["event_id"] != f"drift-{tx['event_id']}"
                or child["publication_effective_index"] != clock + 1
                or tx["publication_effective_index"] != clock + 1
                or not LATENCY <= clock < ROWS):
            raise ValueError("Replay ancestry mismatch")
        eligible = [p["row_id"] for p in t.predictions[:clock-LATENCY+1]
                    if p["checkpoint_sha256"] == tx["parent_checkpoint_sha256"]]
        # Reconstruct the exact reservoir order independently of label values.
        while seen <= clock - LATENCY:
            row = t.predictions[seen]["row_id"]
            seen += 1
            if seen <= PRIMARY_ONLINE_RESERVOIR_CAPACITY:
                reservoir.append(row)
            else:
                slot = sampling.randrange(seen)
                if slot < PRIMARY_ONLINE_RESERVOIR_CAPACITY:
                    reservoir[slot] = row
        excluded = set(current)
        online = [x for x in reservoir if x not in excluded]
        draw = random.Random(REPLAY_SAMPLE_SEED_BASE + tx["event_id"])
        sample = draw.sample(online, min(5000, len(online)))
        expected = draw.sample(list(anchor_ids), 10000-len(sample)) + sample
        if list(replay) != expected:
            raise ValueError("Replay sample differs from paired trajectory")
        if (len(current) != 10000 or list(current) != eligible[-10000:]
                or row_ids_sha256(current) != tx["current_row_ids_sha256"]
                or row_ids_sha256(replay) != tx["replay_row_ids_sha256"]
                or len(replay) != 10000 or len(set(replay)) != 10000
                or set(current).intersection(replay) or len(anchors.intersection(replay)) < 5000
                or any(x not in anchors and origins.get(x, ROWS) + LATENCY > clock for x in replay)):
            raise ValueError("Replay row identity, timing or budget mismatch")


def _events(t, run_id, commit):
    iterator = iter(t.events)
    active = 0
    pending = None
    drifts = 0

    def take(kind, clock, **required):
        event = next(iterator, None)
        if event is None:
            raise ValueError(f"Missing {kind}")
        validate_event(event)
        expected = dict(event_type=kind, logical_clock=clock, run_id=run_id,
                        seed=t.seed, config_sha256=t.config_sha256, git_commit=commit, **required)
        if (any(event.get(k) != v for k, v in expected.items()) or event["event_sha256"]
                != canonical_sha256({k: v for k, v in event.items() if k != "event_sha256"})):
            raise ValueError(f"Invalid {kind} event at {clock}")

    chain = t.checkpoint_chain
    if len(t.detector_observations) != ROWS-LATENCY:
        raise ValueError("Detector observation count mismatch")
    for i, p in enumerate(t.predictions):
        checkpoint = chain[active]["checkpoint_file_sha256"]
        if p["checkpoint_sha256"] != checkpoint:
            raise ValueError("Premature or stale checkpoint")
        take("prediction", i, status="committed", origin_index=i, maturity_index=i+LATENCY,
             neural_checkpoint_sha256=checkpoint, payload={"neural_probability": p["neural_probability"]})
        if i >= LATENCY:
            origin = i-LATENCY
            old = t.predictions[origin]
            fields = dict(origin_index=origin, maturity_index=i,
                          neural_checkpoint_sha256=old["checkpoint_sha256"])
            take("label_release", i, status="mature", **fields)
            obs = t.detector_observations[origin]
            if (obs["origin_index"] != origin or obs["row_id"] != old["row_id"]
                    or obs["maturity_index"] != i or obs["epoch_checkpoint_sha256"] != checkpoint
                    or obs["prediction_checkpoint_sha256"] != old["checkpoint_sha256"]):
                raise ValueError("Detector source mismatch")
            take("detector_observation", i, **fields, status=obs["reason"],
                 payload={k: obs[k] for k in ("epoch_id", "epoch_checkpoint_sha256",
                                              "admitted", "error", "drift_detected")})
            if obs["drift_detected"]:
                if pending or not obs["admitted"]:
                    raise ValueError("Invalid drift admission")
                drifts += 1
                pending = f"drift-{drifts}"
                take("drift_event", i, event_id=pending, status="confirmed", **fields)
        if active + 1 < len(chain) and chain[active+1]["publication_effective_index"] == i+1:
            active += 1
            child = chain[active]
            if not pending or pending != child["event_id"]:
                raise ValueError("Child lacks matching drift")
            take("neural_publication", i, parent_event_id=pending, status="published",
                 neural_checkpoint_sha256=child["checkpoint_file_sha256"],
                 evidence_sha256=child["evidence_sha256"],
                 payload=dict(publication_effective_index=i+1, child_state_sha256=child["child_state_sha256"]))
            pending = None
    if pending:
        take("neural_transaction", ROWS-1, status="right_censored", parent_event_id=pending)
    if (next(iterator, None) is not None or active+1 != len(chain)
            or bool(pending) != (t.pending_neural_transaction is not None)
            or pending and pending != f"drift-{t.pending_neural_transaction['event_id']}"):
        raise ValueError("Unexpected terminal event or checkpoint")


def join_snapshot(t, *, attempt, binding, run_id, commit, config_sha256, anchor_ids, sealed_root):
    """Controller supplies independent pins, trusted paths and a quiescent snapshot."""
    seed = binding["seed"]
    if (type(seed) is not int or seed not in range(5) or t.seed != seed
            or not TOKEN.fullmatch(run_id) or attempt.name != binding["attempt"]
            or not TOKEN.fullmatch(attempt.name) or not HEX64.fullmatch(config_sha256)
            or not HEX64.fullmatch(binding["private_labels_sha256"])
            or not HEX64.fullmatch(binding["observations_sha256"])
            or binding["original_checkpoint_sha256"] != EXPECTED[str(seed)]
            or t.config_sha256 != config_sha256 or len(t.predictions) != ROWS
            or t.pending_labels != LATENCY or len(commit) != 40
            or any(c not in "0123456789abcdef" for c in commit)
            or any(x["config_sha256"] != config_sha256 for x in t.checkpoint_chain)):
        raise ValueError("Invalid writer snapshot or controller pins")
    if config_sha256 != canonical_sha256(dict(
            seed=seed, monitor_threshold=float(SYSTEM_A_MONITOR_THRESHOLDS[seed]),
            control_plane=asdict(ControlPlaneConfig()))):
        raise ValueError("Unexpected control-plane configuration")
    verify_shared_trajectory(t, label_latency=LATENCY)
    check_child_bytes(seed, t.checkpoint_chain, sealed_root)
    _transactions(t, anchor_ids)
    _events(t, run_id, commit)
    roles = binding["roles"]
    ipc = attempt / "ipc"
    _folder(attempt, uid=0, gid=None, mode=0o711)
    _folder(ipc, uid=roles["escrow_uid"], gid=roles["writer_gid"], mode=0o2710)
    _regular(ipc / LOG_NAME, uid=roles["escrow_uid"], mode=0o400)
    with (ipc / LOG_NAME).open("rb") as stream:
        tail = _journal(stream, t.predictions, binding, run_id)
    result = dict(seed=seed, run_id=run_id, commit=commit, config_sha256=config_sha256,
                  binding_sha256=canonical_sha256(binding), journal_tail=tail,
                  anchor_ids_sha256=row_ids_sha256(anchor_ids),
                  streams={name: records_sha256(getattr(t, name)) for name in STREAMS})
    return dict(result, snapshot_sha256=canonical_sha256(result))


def project_mature_prefix(*, snapshot, snapshot_sha256, binding, attempt):
    """Escrow-side only, after the complete controller join and worker exit.

    Return a detached byte string. Never pass a view of the original array
    or its file descriptor into the Phase-B process.
    """
    from concept_drift_ids.stage10a_privileged_escrow import _load_labels
    if (attempt.name != binding["attempt"] or snapshot["binding_sha256"] != canonical_sha256(binding)
            or snapshot["snapshot_sha256"] != snapshot_sha256
            or canonical_sha256({k: v for k, v in snapshot.items() if k != "snapshot_sha256"})
            != snapshot_sha256):
        raise ValueError("Wrong escrow projection binding")
    label_dir = attempt / "escrow"
    roles = binding["roles"]
    _folder(label_dir, uid=roles["escrow_uid"], gid=roles["escrow_gid"], mode=0o500)
    _regular(label_dir / "labels.npy", uid=roles["escrow_uid"], mode=0o400)
    labels = _load_labels(label_dir / "labels.npy", binding["private_labels_sha256"])
    prefix = labels[:ROWS-LATENCY].tobytes()
    projection = dict(snapshot_sha256=snapshot_sha256, seed=snapshot["seed"],
                      features_sha256=binding["observations_sha256"],
                      targets_sha256=sha256(prefix).hexdigest())
    return prefix, projection


def publish_reader(t, *, attempt, binding, snapshot, snapshot_sha256, sealed_root, reader_gid):
    """After worker exit and replay, expose one read-only projection to Phase B.

    The controller retains the returned projection pin separately. No raw
    source, original model, escrow journal or evaluator target file is copied.
    """
    import os
    from tools.stage10.stage10a_g2_real_input_custodian import _controller_dir, _write_json_exclusive

    roles = binding["roles"]
    _controller_dir(attempt, 0o711)
    if (type(reader_gid) is not int or not 1000 <= reader_gid < 60000
            or reader_gid in (roles["writer_gid"], roles["escrow_gid"])):
        raise ValueError("Reader needs a dedicated group")
    prefix, projection = project_mature_prefix(
        snapshot=snapshot, snapshot_sha256=snapshot_sha256, binding=binding, attempt=attempt)
    names = ("predictions", "events", "replay_transactions", "checkpoint_chain")
    streams = {name: getattr(t, name) for name in names}
    if (t.seed != binding["seed"] or snapshot["seed"] != t.seed
            or any(records_sha256(rows) != snapshot["streams"][name]
                   for name, rows in streams.items())):
        raise ValueError("Phase B stream substitution")
    check_child_bytes(t.seed, t.checkpoint_chain, sealed_root)
    features = attempt / "observations" / "features.npy"
    _folder(features.parent, uid=roles["writer_uid"], gid=roles["writer_gid"], mode=0o500)
    _regular(features, uid=roles["writer_uid"], mode=0o400)

    # Keep the directory private until every member has been verified and synced.
    view = attempt / "reader"
    view.mkdir(mode=0o700)

    def put(name, data, digest):
        if sha256(data).hexdigest() != digest:
            raise ValueError("Phase B file substitution")
        with (view / name).open("xb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())

    put("features.npy", features.read_bytes(), projection["features_sha256"])
    put("prefix", prefix, projection["targets_sha256"])
    for item in t.checkpoint_chain[1:]:
        event = item["event_id"].removeprefix("drift-")
        name = f"seed-{t.seed}-event-{event}.pt"
        put(name, (sealed_root / name).read_bytes(), item["checkpoint_file_sha256"])
    _write_json_exclusive(view / "shared.json", dict(snapshot=snapshot, projection=projection, **streams))
    for path in view.iterdir():
        with path.open("rb") as handle:
            os.fchown(handle.fileno(), 0, reader_gid)
            os.fchmod(handle.fileno(), 0o440)
            os.fsync(handle.fileno())
    os.chown(view, 0, reader_gid)
    view.chmod(0o510)
    for directory in (view, attempt):
        fd = os.open(directory, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    return canonical_sha256(projection)
