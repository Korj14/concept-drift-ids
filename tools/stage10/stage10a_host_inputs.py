"""Controller-only setup. No model loading, daemon start or scientific execution."""
from hashlib import sha256
import os
from pathlib import Path
import re

from concept_drift_ids.stage10a_privileged_escrow import (
    _regular, provision_ipc, SOCKET_NAME, TOKEN,
)
from tools.stage10.stage10a_checkpoint_byte_gate import EXPECTED, EXPECTED_SIZE
from tools.stage10.stage10a_g2_real_input_custodian import (
    _controller_dir, _validate_privileges, _write_json_exclusive, provision_real_stage10a_source,
)


def provision_inputs(*, source_root: Path, checkpoint_root: Path, output_parent: Path,
                     attempt_id: str, seed: int, writer_uid: int, writer_gid: int,
                     escrow_uid: int, escrow_gid: int):
    """One fresh per-seed layout. Original checkpoints remain controller-only."""
    if type(seed) is not int or seed not in range(5) or not TOKEN.fullmatch(attempt_id):
        raise ValueError("Invalid run identity")
    _validate_privileges((writer_uid, writer_gid), (escrow_uid, escrow_gid))
    _controller_dir(checkpoint_root, 0o700)
    for other in (source_root, output_parent):
        if other.is_relative_to(checkpoint_root) or checkpoint_root.is_relative_to(other):
            raise ValueError("Checkpoint vault must be disjoint")
    attempt = output_parent / attempt_id
    if len(os.fsencode(attempt / "ipc" / SOCKET_NAME)) >= 108:
        raise ValueError("Socket path too long")
    for key, digest in EXPECTED.items():
        path = checkpoint_root / f"seed_{key}.pt"
        _regular(path, uid=0, mode=0o400)
        if path.stat().st_size != EXPECTED_SIZE or sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Original checkpoint mismatch for seed {key}")
    roles = dict(writer_uid=writer_uid, writer_gid=writer_gid,
                 escrow_uid=escrow_uid, escrow_gid=escrow_gid)
    from dataclasses import asdict
    from concept_drift_ids.cd_control_plane import canonical_sha256
    from concept_drift_ids.cd_r0_lifecycle import migrate_accepted_r0_v2_state
    initial = migrate_accepted_r0_v2_state(seed, neural_checkpoint_sha256=EXPECTED[str(seed)])
    receipt = provision_real_stage10a_source(
        source_root=source_root, output_parent=output_parent, attempt_id=attempt_id, **roles)
    provision_ipc(attempt=attempt, **roles)
    binding = dict(attempt=attempt_id, seed=seed, roles=roles,
                   observations_sha256=receipt["observations_sha256"],
                   private_labels_sha256=receipt["private_labels_sha256"],
                   original_checkpoint_sha256=EXPECTED[str(seed)],
                   initial_rules_sha256=canonical_sha256(asdict(initial)),
                   treatment_execution_authorized=False)
    _write_json_exclusive(attempt / "input_binding.json", binding)
    fd = os.open(attempt, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    return binding


def check_child_bytes(seed, chain, sealed_root: Path):
    """Check the controller's already isolated snapshot before read-only reuse.

    Caller independently supplies the sealed writer chain. Byte correspondence
    alone cannot attest optimizer state, RNG custody or scientific approval.
    """
    from concept_drift_ids.cd_evidence import verify_checkpoint_chain
    from concept_drift_ids.cd_control_plane import canonical_sha256
    if (type(seed) is not int or seed not in range(5) or not chain
            or chain[0]["checkpoint_file_sha256"] != EXPECTED[str(seed)]
            or chain[0]["event_id"] != "initial" or chain[0]["publication_effective_index"] != 0):
        raise ValueError("Wrong original checkpoint")
    _controller_dir(sealed_root, 0o700)
    verify_checkpoint_chain(chain)
    files = set()
    previous = -1
    for i, item in enumerate(chain):
        clock = item["publication_effective_index"]
        if (type(clock) is not int or clock <= previous or clock > 138530
                or item["record_sha256"] != canonical_sha256(
                    {k: v for k, v in item.items() if k != "record_sha256"})):
            raise ValueError("Checkpoint clock or record mismatch")
        previous = clock
        if i == 0:
            continue
        match = re.fullmatch(r"drift-([1-9][0-9]*)", item["event_id"])
        if not match:
            raise ValueError("Invalid child identity")
        path = sealed_root / f"seed-{seed}-event-{match[1]}.pt"
        _regular(path, uid=0, mode=0o400)
        if path in files or sha256(path.read_bytes()).hexdigest() != item["checkpoint_file_sha256"]:
            raise ValueError("Repeated or substituted child checkpoint")
        files.add(path)
    if files != set(sealed_root.iterdir()):
        raise ValueError("Unexpected child evidence")
    return len(files)
