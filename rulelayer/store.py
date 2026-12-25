"""Hashes and records on disk (protocol 9)."""
import gzip
import hashlib
import json
import os
from pathlib import Path

import numpy as np


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 22):
            h.update(chunk)
    return h.hexdigest()


def hash_arrays(*arrays) -> str:
    """Hash of contents, types and shapes. It does not depend on the file format."""
    h = hashlib.sha256()
    for a in arrays:
        a = np.asarray(a)
        if a.dtype.kind in "OU":
            a = np.array([str(v).encode("utf-8") for v in a.ravel()], dtype="S").reshape(a.shape)
        a = np.ascontiguousarray(a)
        h.update(f"{a.dtype.str}{a.shape}".encode())
        h.update(a.tobytes())
    return h.hexdigest()


def write_json(path, value):
    """Written beside the target and moved, so that an interrupted run leaves no half file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".{os.getpid()}.tmp")
    text = json.dumps(value, indent=1, sort_keys=True, allow_nan=False, default=lambda v: v.item())  # NumPy numbers
    tmp.write_text(text + "\n", "utf-8", newline="\n")
    os.replace(tmp, path)


def write_arrays(path, **arrays):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".{os.getpid()}.tmp.npz")
    np.savez_compressed(tmp, **arrays)
    os.replace(tmp, path)


def without_nan(value, where="") -> tuple:
    """The same data with None in place of values that are not finite, and where these were."""
    if isinstance(value, dict):
        parts = {k: without_nan(v, f"{where}/{k}") for k, v in value.items()}
        return {k: v for k, (v, _) in parts.items()}, [p for _, found in parts.values() for p in found]
    if isinstance(value, (list, tuple)):
        parts = [without_nan(v, f"{where}/{i}") for i, v in enumerate(value)]
        return [v for v, _ in parts], [p for _, found in parts for p in found]
    if isinstance(value, (float, np.floating)) and not np.isfinite(value):
        return None, [where]
    return value, []


def read_arrays(path) -> dict:
    with np.load(path) as z:
        return {k: z[k] for k in z.files}


READING = ("analysis.py", "blinded.py", "claims.py", "programme.py", "simulations.py", "stats.py")


def code_hash(without=()) -> str:
    """One hash over the programs, the list of streams with their hashes, and the pinned versions."""
    here = Path(__file__).resolve().parent
    files = [f for f in sorted(here.glob("*.py")) if f.name not in without] + [here / "manifest.json", here.parent / "requirements.txt"]
    h = hashlib.sha256()
    for f in files:  # line ends do not count: Git may change them
        h.update(f"{f.name}\n".encode() + f.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def run_hash() -> str:
    """The same without the files that only read finished runs. If an error is corrected in one of those,
    this hash shows that the part of the program that made the runs is still the same (9)."""
    return code_hash(READING)


AT_START = {READING: code_hash(READING), (): code_hash()}


def unchanged(without=READING) -> bool:
    """Is the program on the disk still the one that this process has loaded? By default only the part that
    makes the runs counts; with () all of it."""
    return code_hash(without) == AT_START[without]


# ------------------------------------------------------------------ sealed results (protocol 9)
class Sealed(Exception):
    """A result was asked for that may not be read yet."""


def write_sealed(path, value):
    """Compressed JSON. Nobody reads it by accident, and the same content gives the same bytes."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".{os.getpid()}.tmp")
    text = json.dumps(value, separators=(",", ":"), allow_nan=False).encode()
    tmp.write_bytes(gzip.compress(text, 6, mtime=0))
    os.replace(tmp, path)


class Results:
    """The folder of one programme of runs: open status records, sealed results.

    outputs/<programme>/status/<scenario>/<job>/<seed>.json     state, errors, hashes; no result
    outputs/<programme>/sealed/<scenario>/<job>/<seed>/...      the recording, the arms, the outcomes
    outputs/<programme>/<note>.json                             early-check, seed-numbers, verification
    """

    def __init__(self, root):
        self.root = Path(root)

    def status_path(self, scenario, job, seed):
        return self.root / "status" / scenario / job / f"{seed}.json"

    def sealed_path(self, scenario, job, seed):
        return self.root / "sealed" / scenario / job / str(seed)

    def status(self, scenario, job, seed):
        path = self.status_path(scenario, job, seed)
        return json.loads(path.read_text("utf-8")) if path.exists() else None

    def runs(self, scenario=None, job=None):
        """All status records, in order."""
        out = [json.loads(p.read_text("utf-8")) for p in self.root.glob(f"status/{scenario or '*'}/{job or '*'}/[0-9]*.json")]
        return sorted(out, key=lambda s: (s["scenario"], s["job"], s["seed"]))

    def attempts(self) -> list:
        """Records of runs that were set aside."""
        return [json.loads(p.read_text("utf-8")) for p in sorted(self.root.glob("status/*/*/attempt-*.json"))]

    def earlier(self) -> list:
        """Notes of the early check from earlier sets of runs, made before an error in the part that makes the
        runs was corrected (9). They are kept in folders beside this one, under any name. A programme with
        made-up streams looks only at folders whose names begin with its own."""
        own, me, out = self.note("early-check"), self.root.name, []
        for p in self.root.parent.glob("*/early-check.json"):
            made_up = p.parent.name.startswith("synthetic")
            if p.parent.name != me and made_up == me.startswith("synthetic") and (not made_up or p.parent.name.startswith(me)):
                note = json.loads(p.read_text("utf-8"))
                if not own or note["run_sha256"] != own["run_sha256"] and note["given"] < own["given"]:  # no copy, and no later one
                    out.append(note | {"folder": p.parent.name})
        return sorted(out, key=lambda n: n["given"])

    def fingerprint(self) -> str:
        """One hash over every record and note that the analysis relies on, except the verification."""
        files = sorted(self.root.glob("status/*/*/*.json")) + [self.root / f"{n}.json" for n in ("early-check", "seed-numbers")]
        h = hashlib.sha256()
        for p in files:
            h.update(f"{p.relative_to(self.root).as_posix()} {sha256_file(p) if p.exists() else 'absent'}\n".encode())
        return h.hexdigest()

    def intact(self, status) -> bool:
        """Every file of a finished run is there and unchanged."""
        folder = self.sealed_path(status["scenario"], status["job"], status["seed"])
        return all((folder / f).exists() and sha256_file(folder / f) == h for f, h in status["files"].items())

    def note(self, name) -> dict | None:
        """early-check, seed-numbers or verification, if it has been written."""
        path = self.root / f"{name}.json"
        return json.loads(path.read_text("utf-8")) if path.exists() else None

    def set_aside(self, scenario, job, seed):
        """Keeps the record of an attempt under another name, with its files, and frees the place."""
        old, files = self.status_path(scenario, job, seed), self.sealed_path(scenario, job, seed)
        if old.exists():
            k = 1 + len(list(old.parent.glob(f"attempt-*-{seed}.json")))
            if files.exists():
                os.replace(files, files.with_name(f"attempt-{k}-{seed}"))
            os.replace(old, old.with_name(f"attempt-{k}-{seed}.json"))

    def outcomes(self, status, reason: str) -> dict:
        """The only way to a result. `reason` says under which exception of protocol 9 it is read."""
        name = (status["scenario"], status["job"], status["seed"])
        if reason == "analysis":
            record = self.note("verification")
            if not record or not record["passed"]:
                raise Sealed("the verification of Stage 6 has not passed")
            if record["files"].get("/".join(map(str, name))) != status["files"]:
                raise Sealed(f"{name} is not the run that was verified")
        elif reason == "early check, after a no-go":
            if name[1] != "check" or (self.note("early-check") or {}).get("verdict") != "no-go":
                raise Sealed("only a no-go opens the values of the early check")
        elif reason not in ("seed rule", "early check verdict"):  # their programs give out no value
            raise Sealed(f"no such reason: {reason}")
        if not self.intact(status):
            raise Sealed(f"{name} has changed since it was written")
        with gzip.open(self.sealed_path(*name) / "outcomes.json.gz") as f:
            return json.load(f)
