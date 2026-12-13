"""Real Linux UID/AF_UNIX/fsync access-path tests. Disposable fixtures only.

The 138530-row fixture is a disposable private label vault solely to exercise
privilege and protocol mechanics. It does not stand in for the original data
or constitute Stage-10A outcome evidence.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
import pytest

from concept_drift_ids.stage10a_privileged_escrow import (
    _check_prediction, _record_write, provision_ipc, _canonical, _hash, ROWS, SOCKET_NAME,
    LOG_NAME, SCHEMA,
)

WRITER = (54011, 54011)
ESCROW = (54012, 54012)


def test_rejects_wrong_prediction_identity_and_future_clocks():
    r = dict(schema="stage10a-privileged-escrow-v1", attempt_id="custody-test",
             seed=0, run_id="gate-test", row_id="stage10a-logical-000000",
             origin_index=0, maturity_index=5000,
             checkpoint_sha256="a" * 64, neural_probability=0.25)
    assert _check_prediction(r, attempt_id="custody-test", run_id="gate-test",
                             seed=0, clock=0) == r
    for key, bad in (("origin_index", 1), ("maturity_index", 0),
                     ("row_id", "bad"), ("seed", True),
                     ("checkpoint_sha256", "bad"),
                     ("neural_probability", float("nan")),
                     ("neural_probability", 2.0),
                     ("attempt_id", "other")):
        with pytest.raises(ValueError):
            _check_prediction(dict(r, **{key: bad}), attempt_id="custody-test",
                              run_id="gate-test", seed=0, clock=0)
    with pytest.raises(ValueError, match="fields"):
        _check_prediction(dict(r, binary_target=0), attempt_id="custody-test",
                          run_id="gate-test", seed=0, clock=0)


def test_fsync_failure_cannot_return_success(tmp_path, monkeypatch):
    f = tmp_path / "log.jsonl"
    fd = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        def fail(_fd):
            raise OSError("storage fault")
        monkeypatch.setattr(os, "fsync", fail)
        with pytest.raises(OSError, match="storage fault"):
            _record_write(fd, {"event": "prediction", "origin_index": 0}, "0" * 64)
    finally:
        os.close(fd)



# Disposable subprocess only. Keep the actual prediction, detector, replay,
# update and socket code intact. No original model or frozen data is loaded.
_WRITER = """
import json, sys, torch, numpy as np
from pathlib import Path
from dataclasses import asdict
sys.path.insert(0, sys.argv[1])
from concept_drift_ids.cd_shared_runner import AnchorRow
from concept_drift_ids.cd_control_plane import SYSTEM_A_MONITOR_THRESHOLDS, state_dict_sha256
from concept_drift_ids.neural import BinaryMLP
from concept_drift_ids.stage10a_control_runner import Stage10AControlPlaneRunner, UnlabeledStreamRow
from concept_drift_ids.stage10a_privileged_escrow import Stage10AUnixGateway, SOCKET_NAME
root = Path(sys.argv[2])
torch.set_num_threads(1)
torch.manual_seed(7)
model = BinaryMLP(input_features=77, hidden_layers=(4, 2), dropout=.1)
x = np.load(root / 'observations/features.npy', allow_pickle=False)
anchors = [AnchorRow(f'anchor-{i}', x[0], 0) for i in range(10000)]
runner = Stage10AControlPlaneRunner(seed=0, initial_model=model,
    initial_checkpoint_sha256=state_dict_sha256(model),
    monitor_threshold=SYSTEM_A_MONITOR_THRESHOLDS[0], anchor_rows=anchors,
    checkpoint_dir=root/'work', run_id='gate-test', git_commit='b'*40)
rows = [UnlabeledStreamRow(f'stage10a-logical-{i:06d}', row) for i, row in enumerate(x)]
with Stage10AUnixGateway(socket_path=root/'ipc'/SOCKET_NAME, expected_escrow_uid=54012,
                         attempt_id=root.name, run_id='gate-test', seed=0) as gateway:
    result = runner.run(rows, label_gateway=gateway)
with (root/'work'/'trajectory.json').open('x') as out:
    json.dump(asdict(result), out, allow_nan=False)
"""


_READER = """
import hashlib, json, sys, torch
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from concept_drift_ids import stage10a_phase_b_inputs as inputs, stage10a_neural_input as vault
from concept_drift_ids.cd_control_plane import state_dict_sha256
from concept_drift_ids.cd_symbolic_lifecycle import migrate_r0_v2_rules
from concept_drift_ids.cd_symbolic_runner import verify_symbolic_arm_control_plane_isolation
from concept_drift_ids.cd_control_plane import canonical_sha256
from dataclasses import asdict
from concept_drift_ids.neural import BinaryMLP
from concept_drift_ids.symbolic import Rule, Condition

torch.set_num_threads(1)
root = Path(sys.argv[2])
view = root/'reader'
def denied(path, mode):
    try:
        with path.open(mode):
            raise AssertionError(f"Unexpected access to {path.name}")
    except PermissionError:
        pass

for path in ('escrow/labels.npy', 'work/trajectory.json', 'sealed/seed-0-event-1.pt',
             'observations/features.npy', 'evaluator.bin', 'ipc/' + sys.argv[3]):
    denied(root/path, 'rb')
for path in (view/'features.npy', view/'prefix', view/'shared.json', view/'seed-0-event-1.pt'):
    denied(path, 'r+b')
inputs.FROZEN_ROWS = vault.FROZEN_ROWS = 43000
data = json.loads((view/'shared.json').read_bytes())
assert data['snapshot']['snapshot_sha256'] == sys.argv[4]
args = inputs.phase_b_inputs(**data, projection_sha256=sys.argv[5],
                            feature_path=view/'features.npy', prefix=(view/'prefix').read_bytes())
assert len(args['rows']) == 38000 and args['rows'][-1].maturity_index == 42999
assert all(not r.features.flags.writeable for r in args['rows'])
chain = args['checkpoint_chain']
child = view/'seed-0-event-1.pt'
assert hashlib.sha256(child.read_bytes()).hexdigest() == chain[1]['checkpoint_file_sha256']
weights = torch.load(child, map_location='cpu', weights_only=True)['state_dict']
def resolve(digest):
    assert digest == chain[1]['checkpoint_file_sha256']
    model = BinaryMLP(input_features=77, hidden_layers=(4, 2), dropout=.1)
    model.load_state_dict(weights)
    assert state_dict_sha256(model) == chain[1]['child_state_sha256']
    return model.eval()

rule = Rule(rule_id='fixture', lineage_id='fixture', rule_base_version='R0.v2', seed=0,
            conditions=(Condition(args['feature_names'][0], '<=', 0.0),), consequent=0,
            confidence=1, support=.5, covered_count=500, class_precision=1, neural_fidelity=1,
            stability=1, complexity=1, lifecycle_state='active', source_candidate_id='fixture',
            validation_evidence_id='fixture')
state = migrate_r0_v2_rules(seed=0, rules=[rule], neural_checkpoint_sha256=chain[0]['checkpoint_file_sha256'])
def consume(source, variant="R"):
    arm, digest = inputs.consume_arm(
        source_arm=source, variant=variant, initial_state=state,
        initial_sha256=canonical_sha256(asdict(state)), snapshot_sha256=sys.argv[4],
        model_resolver=resolve, projection_sha256=sys.argv[5], feature_path=view/'features.npy',
        prefix=(view/'prefix').read_bytes(), **data)
    assert digest == canonical_sha256(asdict(arm))
    return arm

frozen = consume("c_frozen_symbolic")
drift = consume("d_drift")
periodic = consume("d_periodic")
verify_symbolic_arm_control_plane_isolation([frozen, drift, periodic])
assert not frozen.publications and len(drift.maintenance) == 1
for arm in (drift, periodic):
    record = arm.maintenance[0]
    assert len(record.generation_row_ids) == len(record.validation_row_ids) == 10000
    assert set(record.generation_row_ids).isdisjoint(record.validation_row_ids)
    assert record.lifecycle.lifecycle is not None
    assert record.validation_completion_clock < 43000
    print(arm.arm, record.status, record.validation_completion_clock, record.candidate_count)
print('Verified three primary arm digests and private file denial', flush=True)
for source, variant, baseline in [('d_drift', 'S-CF-D', drift), ('d_periodic', 'S-CF-P', periodic)]:
    for method in (variant, 'S-H5'):
        arm = consume(source, method)
        assert arm.shared_identity_sha256 == baseline.shared_identity_sha256
        assert arm.variant == method and arm.source_arm == source
        first = arm.opportunities[0]
        count = 5000 if method == 'S-H5' else 10000
        assert len(first.generation_row_ids) == len(first.validation_row_ids) == count
        assert set(first.generation_row_ids).isdisjoint(first.validation_row_ids)
        if method != 'S-H5':
            assert first.validation_row_ids == baseline.maintenance[0].validation_row_ids
            assert not first.independently_confirmed_candidate_ids
        print(source, method, first.status, first.maintenance_effective_index, flush=True)
"""


def _replay_and_consume(attempt, t, snapshot, prefix, projection, parent, binding):
    from concept_drift_ids.cd_control_plane import canonical_sha256
    from tools.stage10.stage10a_update_replay import verify_update

    # The controller rebuilds inputs from released evidence only after writer exit.
    x = np.load(attempt / "observations/features.npy", allow_pickle=False)
    tx, = t.replay_transactions
    lookup = {f"anchor-{i}": (x[0], 0) for i in range(10000)}
    lookup.update({t.predictions[i]["row_id"]: (x[i], y) for i, y in enumerate(prefix)
                   if i + 5000 <= tx["action_clock"]})
    digest = verify_update(seed=0, parent=parent, parent_record=t.checkpoint_chain[0],
                           child_record=t.checkpoint_chain[1], tx=tx, lookup=lookup)
    assert digest == t.final_state_sha256
    print("Replayed child state and all epoch losses from released rows")

    # Separate reader UID gets only the projected labels and sealed evidence.
    from tools.stage10.stage10a_phase_a_join import publish_reader
    (attempt / "evaluator.bin").write_bytes(os.urandom(16))
    (attempt / "evaluator.bin").chmod(0o400)
    handoff = dict(attempt=attempt, binding=binding, snapshot=snapshot,
                   snapshot_sha256=snapshot["snapshot_sha256"], sealed_root=attempt / "sealed")
    with pytest.raises(ValueError, match="dedicated group"):
        publish_reader(t, reader_gid=WRITER[1], **handoff)
    pin = publish_reader(t, reader_gid=54013, **handoff)
    assert pin == canonical_sha256(projection)
    assert {p.name for p in (attempt / "reader").iterdir()} == {
        "shared.json", "prefix", "features.npy", "seed-0-event-1.pt"}
    run = subprocess.run(
        [sys.executable, "-I", "-B", "-c", _READER, str(attempt.parent / "read_only_source"),
         str(attempt), LOG_NAME, snapshot["snapshot_sha256"], pin],
        user=54013, group=54013, extra_groups=(), cwd="/", env={"OPENBLAS_NUM_THREADS": "1"},
        stdin=subprocess.DEVNULL, text=True, capture_output=True, timeout=300)
    print(run.stdout)
    assert run.returncode == 0, run.stderr


def _verify_completed_fixture(attempt, labels, sha, monkeypatch):
    import torch
    from dataclasses import asdict
    from concept_drift_ids.neural import BinaryMLP
    from concept_drift_ids.cd_shared_runner import SharedTrajectory, ControlPlaneConfig
    from concept_drift_ids.cd_control_plane import (
        SYSTEM_A_MONITOR_THRESHOLDS, canonical_sha256, state_dict_sha256,
    )
    from concept_drift_ids import stage10a_privileged_escrow as transport
    from tools.stage10 import stage10a_phase_a_join as join

    # Only this test uses a shortened stream and a synthetic initial state pin.
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(7)
        parent = BinaryMLP(input_features=77, hidden_layers=(4, 2), dropout=.1)
        initial = state_dict_sha256(parent)
    monkeypatch.setitem(join.EXPECTED, "0", initial)
    monkeypatch.setattr(join, "ROWS", len(labels))
    monkeypatch.setattr(transport, "ROWS", len(labels))
    work = attempt / "work"
    sealed = attempt / "sealed"
    sealed.mkdir(mode=0o700)
    assert {p.name for p in work.iterdir()} == {"trajectory.json", "seed-0-event-1.pt"}
    for path in work.iterdir():
        assert path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1
        assert path.stat().st_uid == WRITER[0]
        os.chown(path, 0, 0)
        path.chmod(0o400)
    child = work / "seed-0-event-1.pt"
    child.rename(sealed / child.name)
    t = SharedTrajectory(**json.loads((work / "trajectory.json").read_bytes()))
    assert len(t.replay_transactions) == 1
    assert t.checkpoint_chain[0]["child_state_sha256"] == initial
    binding = dict(seed=0, attempt=attempt.name, private_labels_sha256=sha,
                   observations_sha256=_hash((attempt / "observations/features.npy").read_bytes()),
                   original_checkpoint_sha256=initial,
                   roles=dict(writer_uid=WRITER[0], escrow_uid=ESCROW[0], escrow_gid=ESCROW[1], writer_gid=WRITER[1]))
    config = canonical_sha256(dict(seed=0, monitor_threshold=SYSTEM_A_MONITOR_THRESHOLDS[0],
                                   control_plane=asdict(ControlPlaneConfig())))
    snapshot = join.join_snapshot(t, attempt=attempt, binding=binding, run_id="gate-test",
                                  commit="b"*40, config_sha256=config,
                                  anchor_ids=[f"anchor-{i}" for i in range(10000)], sealed_root=sealed)
    prefix, projection = join.project_mature_prefix(
        snapshot=snapshot, snapshot_sha256=snapshot["snapshot_sha256"], binding=binding, attempt=attempt)
    assert prefix == labels[:-5000].tobytes()
    assert projection["targets_sha256"] == _hash(prefix)
    assert set(snapshot["streams"]) == set(join.STREAMS)
    _replay_and_consume(attempt, t, snapshot, prefix, projection, parent, binding)
    print(f"Fixture joined {len(t.predictions)} predictions, {len(prefix)} grants, "
          f"{t.pending_labels} censored, one child effective at "
          f"{t.checkpoint_chain[1]['publication_effective_index']}, six streams")


@pytest.mark.parametrize("complete", [False, True], ids=["abort", "complete"])
@pytest.mark.skipif(sys.platform != "linux" or os.geteuid() != 0 or
                    not shutil.which("setpriv"),
                    reason="requires a controlled root Linux host with setpriv")
def test_actual_distinct_uids_socket_commit_and_delayed_label_boundary(complete, monkeypatch):
    import importlib.util
    root = Path(importlib.util.find_spec("concept_drift_ids.stage10a_privileged_escrow").origin).parents[2]
    py = sys.executable
    with tempfile.TemporaryDirectory(prefix="stage10a-escrow-", dir="/tmp") as temporary:
        base = Path(temporary)
        os.chmod(base, 0o711)
        # Hosted checkout ancestors may be mode 0700 under /home/runner.
        # Root stages exact source into a disposable read-only public-traverse
        # directory instead of weakening permissions on the checkout itself.
        source_dir = base / "read_only_source"
        source_dir.mkdir(mode=0o755)
        shutil.copytree(
            root / "src" / "concept_drift_ids",
            source_dir / "concept_drift_ids",
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        for path in sorted(source_dir.rglob("*"), reverse=True):
            os.chown(path, 0, 0)
            os.chmod(path, 0o555 if path.is_dir() else 0o444)
        os.chmod(source_dir, 0o555)
        attempt = base / "custody-test"
        attempt.mkdir(mode=0o711)
        label_dir = attempt / "escrow"
        label_dir.mkdir(mode=0o700)
        label_path = label_dir / "labels.npy"
        labels = (np.arange(ROWS) % 2).astype(np.uint8)
        if complete:
            indices = np.arange(43000)
            labels = ((indices >= 12000) ^ (indices % 10 == 0)).astype(np.uint8)
            features = np.random.default_rng(7).standard_normal((len(labels), 77), dtype=np.float32)
            obs = attempt / "observations"
            obs.mkdir(mode=0o700)
            np.save(obs / "features.npy", features)
            os.chown(obs / "features.npy", *WRITER)
            os.chown(obs, *WRITER)
            obs.chmod(0o500)
            manifests = base / "data/manifests"
            manifests.mkdir(parents=True)
            for name in ("sudden_benign_v1.json", "sudden_benign_v1_preprocessing_v1.json"):
                shutil.copyfile(root / "data/manifests" / name, manifests / name)
                (manifests / name).chmod(0o444)
            (obs / "features.npy").chmod(0o400)
            (attempt / "work").mkdir(mode=0o700)
            os.chown(attempt / "work", *WRITER)
        np.save(label_path, labels, allow_pickle=False)
        sha = hashlib.sha256(label_path.read_bytes()).hexdigest()
        os.chown(label_path, *ESCROW)
        os.chmod(label_path, 0o400)
        os.chown(label_dir, *ESCROW)
        os.chmod(label_dir, 0o500)
        provision_ipc(attempt=attempt, writer_uid=WRITER[0], writer_gid=WRITER[1],
                      escrow_uid=ESCROW[0], escrow_gid=ESCROW[1])
        ipc = attempt / "ipc"
        code_server = (
            f"import sys;sys.path.insert(0,{str(source_dir)!r});"
            f"import concept_drift_ids.stage10a_privileged_escrow as transport;transport.ROWS={len(labels)};"
            "from concept_drift_ids.stage10a_privileged_escrow import serve;"
            f"serve(attempt=__import__('pathlib').Path({str(attempt)!r}),"
            "attempt_id='custody-test',run_id='gate-test',seed=0,"
            f"writer_uid={WRITER[0]},writer_gid={WRITER[1]},"
            f"escrow_uid={ESCROW[0]},escrow_gid={ESCROW[1]},labels_sha256={sha!r})"
        )
        server = subprocess.Popen(
            ["setpriv", "--reuid", str(ESCROW[0]), "--regid", str(ESCROW[1]),
             "--clear-groups", py, "-c", code_server],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        try:
            sock = ipc / SOCKET_NAME
            for _ in range(150):
                if sock.exists():
                    break
                if server.poll() is not None:
                    raise AssertionError(server.communicate()[1].decode())
                time.sleep(.04)
            else:
                raise AssertionError("Escrow server did not bind")
            code_writer = (
                f"import sys;sys.path.insert(0,{str(source_dir)!r});"
                "from concept_drift_ids.stage10a_privileged_escrow import Stage10AUnixGateway;"
                "from pathlib import Path;"
                f"g=Stage10AUnixGateway(socket_path=Path({str(sock)!r}),"
                f"expected_escrow_uid={ESCROW[0]},attempt_id='custody-test',"
                "run_id='gate-test',seed=0);"
                "exec('for i in range(5001):\\n"
                " r=g.commit_prediction(seed=0,run_id=\\\"gate-test\\\","
                "row_id=f\\\"stage10a-logical-{i:06d}\\\",origin_index=i,"
                "maturity_index=i+5000,checkpoint_sha256=\\\"a\\\"*64,"
                "neural_probability=0.25)\\n"
                " if i<5000: assert r is None\\n"
                " else: assert (r.origin_index,r.binary_target)==(0,0)\\n');"
                "g.close()"
            )
            writer_args = (["-I", "-B", "-c", _WRITER, str(source_dir), str(attempt)]
                           if complete else ["-c", code_writer])
            run = subprocess.run(
                ["setpriv", "--reuid", str(WRITER[0]), "--regid", str(WRITER[1]),
                 "--clear-groups", py, *writer_args],
                capture_output=True, text=True, timeout=600 if complete else 55,
            )
            assert run.returncode == 0, run.stderr
            out, err = server.communicate(timeout=20)
            if complete:
                assert server.returncode == 0, err.decode()
                _verify_completed_fixture(attempt, labels, sha, monkeypatch)
                return
            # Incomplete 5001-row attempt must not be mistaken for a complete run.
            assert server.returncode != 0
            events = (ipc / LOG_NAME).read_text().splitlines()
            assert len(events) == 5002
            first = json.loads(events[0])
            last = json.loads(events[-1])
            assert first["origin_index"] == 0 and first["event"] == "prediction"
            assert last["event"] == "label_grant" and last["origin_index"] == 0
            assert last["logical_clock"] == 5000
            prev = _hash(_canonical({"attempt_id": "custody-test", "seed": 0,
                                     "labels_sha256": sha, "schema": SCHEMA}))
            for line in events:
                e = json.loads(line)
                assert e["previous_event_sha256"] == prev
                own = e.pop("event_sha256")
                assert _hash(_canonical(e)) == own
                prev = own
            assert not any(json.loads(x)["event"] == "complete" for x in events)
            # An incomplete attempt remains one-shot; no second launch may
            # reuse or overwrite its committed log even with the same UID.
            previous = hashlib.sha256((ipc / LOG_NAME).read_bytes()).hexdigest()
            retry = subprocess.run(
                ["setpriv", "--reuid", str(ESCROW[0]), "--regid", str(ESCROW[1]),
                 "--clear-groups", py, "-c", code_server],
                capture_output=True, text=True, timeout=10,
            )
            assert retry.returncode != 0
            assert "File exists" in retry.stderr
            assert hashlib.sha256((ipc / LOG_NAME).read_bytes()).hexdigest() == previous
            # Writer cannot read private labels OR the escrow-owned journal.
            code_deny = (
                "import os,sys;"
                f"paths=[{str(label_path)!r},{str(ipc / LOG_NAME)!r}];"
                "exec('for p in paths:\\n"
                " try:open(p,\\\"rb\\\");raise AssertionError(\\\"leak\\\")\\n"
                " except PermissionError:pass\\n')"
            )
            denied = subprocess.run(
                ["setpriv", "--reuid", str(WRITER[0]), "--regid", str(WRITER[1]),
                 "--clear-groups", py, "-c", code_deny],
                capture_output=True, text=True, timeout=10,
            )
            assert denied.returncode == 0, denied.stderr
        finally:
            if server.poll() is None:
                server.kill()
                server.communicate(timeout=10)
