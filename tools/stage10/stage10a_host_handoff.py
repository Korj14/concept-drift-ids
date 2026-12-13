"""Source-only Linux handoff. No learner, prediction, label grant or outcome."""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from concept_drift_ids import stage10a_privileged_escrow as escrow
from tools.stage10.stage10a_g2_real_input_custodian import (
    _controller_dir, _write_json_exclusive,
)

WRITER, ESCROW, READER = 54011, 54012, 54013


def publish_features(attempt, expected_digest, reader_gid):
    """After the writer exits, copy verified bytes into controller ownership."""
    source = attempt / "observations" / "features.npy"
    escrow._folder(source.parent, uid=WRITER, gid=WRITER, mode=0o500)
    escrow._regular(source, uid=WRITER, mode=0o400)
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != expected_digest:
        raise ValueError("Feature bytes changed before handoff")
    directory = attempt / "reader"
    directory.mkdir(mode=0o700)
    target = directory / "features.npy"
    with target.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fchown(f.fileno(), 0, reader_gid)
        os.fchmod(f.fileno(), 0o440)
        os.fsync(f.fileno())
    os.chown(directory, 0, reader_gid)
    os.chmod(directory, 0o510)
    for path in (directory, attempt):
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    return target


def check(attempt):
    _controller_dir(attempt, 0o711)
    receipt = attempt / "source_custody_receipt.json"
    escrow._regular(receipt, uid=0, mode=0o400)
    data = json.loads(receipt.read_bytes())
    if (data["attempt"] != attempt.name or data["principal_uids"] != dict(writer=WRITER, escrow=ESCROW)
            or data["stage10a_treatment_execution_authorized"] is not False
            or data["same_host_kernel_access_probe_passed"] is not True
            or data["shape"] != [escrow.ROWS, 77]):
        raise ValueError("Unexpected custody receipt")
    sock = attempt / "ipc" / escrow.SOCKET_NAME
    if len(os.fsencode(sock)) >= 108:
        raise ValueError("Socket path too long")
    escrow.provision_ipc(attempt=attempt, writer_uid=WRITER, writer_gid=WRITER,
                         escrow_uid=ESCROW, escrow_gid=ESCROW)
    # Keep the workers out of the checkout and the controller environment.
    code = attempt / "transport.py"
    with code.open("xb") as output:
        output.write(Path(escrow.__file__).read_bytes())
    code.chmod(0o444)
    def worker(uid, script, *args, private=False):
        return subprocess.Popen(
            [sys.executable, "-I", "-B", "-c", script, str(attempt), *args],
            user=uid, group=uid, extra_groups=(), cwd="/", env={"OPENBLAS_NUM_THREADS": "1"},
            stdin=subprocess.PIPE if private else subprocess.DEVNULL, close_fds=True)

    common = """
from pathlib import Path
import sys, hashlib
root = Path(sys.argv[1])
# The vault permits traversal only. Load the exact root-owned file
# directly so Python never needs to enumerate the directory.
import importlib.util
spec = importlib.util.spec_from_file_location("transport", root / "transport.py")
t = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = t
spec.loader.exec_module(t)
def denied(path, mode='rb'):
    try:
        with path.open(mode):
            raise RuntimeError("Unexpected worker access")
    except PermissionError:
        pass
def verify(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sys.argv[2]:
        raise RuntimeError("Feature identity mismatch")
"""
    server = worker(ESCROW, common + """
denied(root/'observations/features.npy')
try:
    t.serve(attempt=root, attempt_id=root.name, run_id='source-only', seed=0,
            writer_uid=54011, writer_gid=54011, escrow_uid=54012, escrow_gid=54012,
            labels_sha256=sys.stdin.readline().strip())
except ConnectionError as exc:
    if str(exc) != "Writer disconnected or aborted before final seal":
        raise
else:
    raise RuntimeError("A source-only attempt cannot complete a prediction stream")
""", private=True)
    children = [server]
    try:
        server.stdin.write((data["private_labels_sha256"] + "\n").encode("ascii"))
        server.stdin.close()
        for _ in range(300):
            if server.poll() is not None:
                raise RuntimeError("Escrow exited before connection")
            if sock.is_socket() and sock.stat().st_mode & 0o777 == 0o660:
                break
            time.sleep(.05)
        else:
            raise TimeoutError("Escrow not ready")
        writer = worker(WRITER, common + """
verify(root/'observations/features.npy')
denied(root/'escrow/labels.npy')
denied(root/'ipc'/t.LOG_NAME)
with t.Stage10AUnixGateway(socket_path=root/'ipc'/t.SOCKET_NAME,
        expected_escrow_uid=54012, attempt_id=root.name, run_id='source-only', seed=0):
    pass
""", data["observations_sha256"])
        children.append(writer)
        if writer.wait(timeout=60) or server.wait(timeout=30):
            raise RuntimeError("Source-only connection failed")
        if (attempt / "ipc" / escrow.LOG_NAME).stat().st_size != 0:
            raise RuntimeError("Unexpected escrow traffic")
        publish_features(attempt, data["observations_sha256"], READER)
        reader = worker(READER, common + """
verify(root/'reader/features.npy')
denied(root/'reader/features.npy', 'r+b')
denied(root/'observations/features.npy')
denied(root/'escrow/labels.npy')
denied(root/'ipc'/t.LOG_NAME)
denied(root/'source_custody_receipt.json')
""", data["observations_sha256"])
        children.append(reader)
        if reader.wait(timeout=60):
            raise RuntimeError("Read-only handoff failed")
    finally:
        for process in children:
            if process.poll() is None:
                process.kill()
                process.wait()
    _write_json_exclusive(attempt / "handoff.json", dict(
        attempt=attempt.name, worker_exit_verified=True, read_only_features_verified=True,
        escrow_connection_verified=True, predictions=0, label_grants=0,
        treatment_execution_authorized=False))


if __name__ == "__main__":
    check(Path(sys.argv[1]))
