"""Stage 10A host orchestration. No CLI, release authority or original model loader."""
from dataclasses import asdict
from hashlib import sha256
import json
import os
import re
import signal
import stat
import subprocess
import sys
import time

import numpy as np

from concept_drift_ids.cd_control_plane import (
    SYSTEM_A_MONITOR_THRESHOLDS, canonical_sha256, state_dict_sha256,
)
from concept_drift_ids.cd_shared_runner import ControlPlaneConfig, SharedTrajectory
from concept_drift_ids.stage10a_privileged_escrow import SOCKET_NAME, _roles, _folder
from tools.stage10 import stage10a_phase_a_join as join
from tools.stage10.stage10a_g2_real_input_custodian import _controller_dir, _write_json_exclusive
from tools.stage10.stage10a_update_replay import verify_update

_ORIGINALS = frozenset(join.EXPECTED.values())
ARMS = (("R", "c_frozen_symbolic"), ("R", "d_drift"), ("R", "d_periodic"),
        ("S-CF-D", "d_drift"), ("S-CF-P", "d_periodic"),
        ("S-H5", "d_drift"), ("S-H5", "d_periodic"))


def _persist(path, payload):
    _write_json_exclusive(path, payload)
    fd = os.open(path.parent, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _start(argv, uid, gid, output):
    return subprocess.Popen(
        [sys.executable, "-I", "-B", *argv], user=uid, group=gid, extra_groups=(),
        cwd="/", env={"OPENBLAS_NUM_THREADS": "1"}, close_fds=True, start_new_session=True,
        stdin=subprocess.DEVNULL, stdout=output, stderr=subprocess.DEVNULL, umask=0o077)


def _stop(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    proc.wait()


def _workers(attempt, roles, escrow, writer, timeout):
    server = _start(escrow, roles["escrow_uid"], roles["escrow_gid"], subprocess.DEVNULL)
    try:
        sock = attempt / "ipc" / SOCKET_NAME
        deadline = time.monotonic() + 30
        while not (sock.is_socket() and stat.S_IMODE(sock.stat().st_mode) == 0o660):
            if server.poll() is not None or time.monotonic() >= deadline:
                raise RuntimeError("Escrow unavailable")
            time.sleep(.05)
        process = _start(writer, roles["writer_uid"], roles["writer_gid"], subprocess.DEVNULL)
        try:
            if process.wait(timeout=timeout) or server.wait(timeout=30):
                raise RuntimeError("Writer or escrow failed")
        finally:
            _stop(process)
    finally:
        _stop(server)


def _take_custody(attempt, roles, seed):
    work, sealed = attempt / "work", attempt / "sealed"
    _folder(work, uid=roles["writer_uid"], gid=roles["writer_gid"], mode=0o700)
    os.chown(work, 0, 0)
    sealed.mkdir(mode=0o700)
    for path in work.iterdir():
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != roles["writer_uid"]
                or info.st_nlink != 1 or (path.name != "trajectory.json" and
                not re.fullmatch(rf"seed-{seed}-event-[1-9][0-9]*\.pt", path.name))):
            raise ValueError("Unexpected writer output")
        os.chown(path, 0, 0)
        path.chmod(0o400)
        if path.name != "trajectory.json":
            path.rename(sealed / path.name)
    return SharedTrajectory(**json.loads((work / "trajectory.json").read_bytes()))


def _replay(t, attempt, binding, anchors, parent_for, prefix):
    raw = (attempt / "observations/features.npy").read_bytes()
    if sha256(raw).hexdigest() != binding["observations_sha256"]:
        raise ValueError("Replay feature identity mismatch")
    from io import BytesIO
    x = np.load(BytesIO(raw), allow_pickle=False)
    lookup = {a.row_id: (a.features, a.label) for a in anchors}
    seen = 0
    chain = t.checkpoint_chain
    parent = parent_for(chain[0]["checkpoint_file_sha256"])
    if (chain[0]["checkpoint_file_sha256"] != binding["original_checkpoint_sha256"]
            or state_dict_sha256(parent) != chain[0]["child_state_sha256"]):
        raise ValueError("Initial model mismatch")
    for i, tx in enumerate(t.replay_transactions):
        limit = tx["action_clock"] - join.LATENCY + 1
        if not seen <= limit <= len(prefix):
            raise ValueError("Invalid replay maturity")
        for j in range(seen, limit):
            lookup[t.predictions[j]["row_id"]] = (x[j], prefix[j])
        seen = limit
        if i:
            parent = parent_for(chain[i]["checkpoint_file_sha256"])
        verify_update(seed=t.seed, parent=parent, parent_record=chain[i],
                      child_record=chain[i+1], tx=tx, lookup=lookup)


def retain_arms(directory, *, reader, reader_id, seed, snapshot_pin, projection_pin,
                initial_pin, timeout):
    """Each worker returns one JSON trajectory through a private pipe."""
    records = []
    for variant, source in ARMS:
        path = directory / f"{variant}-{source}.json"
        record = dict(seed=seed, variant=variant, source=source, snapshot_sha256=snapshot_pin)
        try:
            proc = _start([*reader, snapshot_pin, projection_pin, initial_pin, variant, source],
                          reader_id, reader_id, subprocess.PIPE)
            try:
                data, _ = proc.communicate(timeout=timeout)
                if proc.returncode:
                    raise RuntimeError(f"Reader exit {proc.returncode}")
            finally:
                _stop(proc)
            result = json.loads(data)
            arm = result["arm"]
            if (arm["seed"] != seed or arm["shared_identity_sha256"] != snapshot_pin
                    or canonical_sha256(arm["initial_state"]) != initial_pin
                    or arm.get("variant", "R") != variant
                    or arm["arm" if variant == "R" else "source_arm"] != source
                    or canonical_sha256(arm) != result["digest"]):
                raise ValueError("Wrong arm identity")
            record.update(status="sealed", arm_sha256=result["digest"])
        except (RuntimeError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired, OSError) as exc:
            record.update(status="failed", reason=type(exc).__name__)
            if isinstance(exc, RuntimeError):
                record["reason"] = str(exc)
            result = None
        _persist(path, dict(record=record, result=result))
        records.append(record)
    return records


def _prepare_seed(*, attempt, binding, run_id, commit, anchors, parent_for,
                        escrow, writer, reader, reader_id, timeout=600):
    """Exercise the controller with staged synthetic workers only.

    The real source custodian never issues a disposable binding. Reject actual
    checkpoint identities even if a caller mislabels the supplied inputs.
    """
    seed, roles = binding["seed"], binding["roles"]
    _controller_dir(attempt, 0o711)
    _roles(**roles)
    if (binding["original_checkpoint_sha256"] in _ORIGINALS
            or binding.get("disposable") is not True or (attempt / "input_binding.json").exists()
            or (attempt / "source_custody_receipt.json").exists()
            or binding["attempt"] != attempt.name or not 1000 <= reader_id < 60000
            or reader_id in roles.values() or type(seed) is not int or seed not in range(5)):
        raise ValueError("Disposable host binding required")
    directory = attempt / "results"
    directory.mkdir(mode=0o700)
    _persist(directory / "binding.json", binding)
    work = attempt / "work"
    work.mkdir(mode=0o700)
    os.chown(work, roles["writer_uid"], roles["writer_gid"])
    _workers(attempt, roles, escrow, writer, timeout)
    t = _take_custody(attempt, roles, seed)
    config = canonical_sha256(dict(seed=seed, monitor_threshold=SYSTEM_A_MONITOR_THRESHOLDS[seed],
                                   control_plane=asdict(ControlPlaneConfig())))
    snapshot = join.join_snapshot(t, attempt=attempt, binding=binding, run_id=run_id,
                                  commit=commit, config_sha256=config,
                                  anchor_ids=[a.row_id for a in anchors], sealed_root=attempt/"sealed")
    pin = snapshot["snapshot_sha256"]
    prefix, _ = join.project_mature_prefix(snapshot=snapshot, snapshot_sha256=pin,
                                           binding=binding, attempt=attempt)
    _replay(t, attempt, binding, anchors, parent_for, prefix)
    _persist(directory / "snapshot.json", snapshot)
    return snapshot


def _compare_seed(snapshot, *, attempt, binding, reader, reader_id, timeout=600, **unused):
    # Reopen only this seed. Do not keep five full trajectories in memory.
    directory = attempt / "results"
    pin = snapshot["snapshot_sha256"]
    if (json.loads((directory / "snapshot.json").read_bytes()) != snapshot
            or canonical_sha256(binding) != snapshot["binding_sha256"]):
        raise ValueError("Phase A evidence changed")
    t = SharedTrajectory(**json.loads((attempt / "work/trajectory.json").read_bytes()))
    projection = join.publish_reader(t, attempt=attempt, binding=binding, snapshot=snapshot,
                                     snapshot_sha256=pin, sealed_root=attempt/"sealed",
                                     reader_gid=reader_id)
    records = retain_arms(directory, reader=reader, reader_id=reader_id, seed=snapshot['seed'],
                          snapshot_pin=pin, projection_pin=projection,
                          initial_pin=binding["initial_rules_sha256"], timeout=timeout)
    return records


def run_disposable_cohort(jobs, *, output):
    """Run the proposed five-seed schedule without authorizing original data."""
    _controller_dir(output, 0o700)
    if (set(jobs) != set(range(5)) or any(type(k) is not int or
            jobs[k]["binding"]["seed"] != k for k in jobs)
            or len({j["attempt"].resolve() for j in jobs.values()}) != 5
            or len({j["commit"] for j in jobs.values()}) != 1
            or len({j["binding"]["observations_sha256"] for j in jobs.values()}) != 1
            or len({j["binding"]["private_labels_sha256"] for j in jobs.values()}) != 1):
        raise ValueError("Expected five distinct matched attempts")
    _persist(output / "started.json", {str(i): canonical_sha256(jobs[i]["binding"]) for i in range(5)})
    snapshots, status = {}, {}
    for i in range(5):
        try:
            seal = _prepare_seed(**jobs[i])
            if (seal["seed"] != i or seal["snapshot_sha256"] != canonical_sha256(
                    {k: v for k, v in seal.items() if k != "snapshot_sha256"})):
                raise ValueError("Invalid seed seal")
            snapshots[i] = seal
            status[i] = dict(stage="A", status="sealed", snapshot_sha256=seal["snapshot_sha256"])
        except Exception as error:
            status[i] = dict(stage="A", status="failed", reason=type(error).__name__)
        _persist(output / f"phase-a-{i}.json", status[i])
    if len(snapshots) != 5:
        return status
    for i in range(5):
        try:
            records = _compare_seed(snapshots[i], **jobs[i])
            complete = ([(r["variant"], r["source"]) for r in records] == list(ARMS)
                        and all(r["status"] == "sealed" for r in records))
            status[i] = dict(stage="B", status="sealed" if complete else "incomplete", arms=records)
        except Exception as error:
            status[i] = dict(stage="B", status="failed", reason=type(error).__name__)
        _persist(output / f"phase-b-{i}.json", status[i])
    return status
