"""Runs of the study, one seed at a time, with a record of each (protocol 8.6, 9, 10).

    python -m rulelayer.run <job> <scenario> <first seed>-<last seed> [--workers 4] [--programme study]
    python -m rulelayer.run status [--programme study]

Jobs:
    primary        the recording, all 21 arms, lambda 0.7 and 0.9; on the first 10 seeds also the factor
                   modules that share the recording (P1o, P2, accept-all, evidence horizons)
    latency-0, latency-10000, detector-B2      a recording of their own, 4 arms, first 10 seeds
    forest         the adaptive random forest, first 10 seeds
    corrected      SC1-SC4 on the corrected dataset, 18 arms, first 40 seeds
    further        SC6-wed14 and the other further streams of SC5, SC6 and SC7 (11.7), 18 arms, 5 seeds
    new-...        SC4 and SC7 with another new attack (11.8), 18 arms, first 10 seeds
    check          the early check: EC1 and EC2, arms N and F

It prints and records states and error messages only, never a result. A finished run is skipped, so
the same command goes on after an interruption. A run that the computer stopped (no memory, disk
full, switched off) has not ended: it is noted and runs again, with the same seed and code. An error
of the code or the data is a failure: it is kept and never repeated. One exception is the early
check, which protocol 10.1 repeats as a whole after a repair: --again.

Real scenarios run only with the frozen code (frozen.json). SYN-SC1 ... SYN-EC2 are their made-up
counterparts; with -small at the end they have a tenth of the size.
"""
import argparse
import json
import os
import platform
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from concurrent.futures.process import BrokenProcessPool
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from .settings import CONFIRMATORY_ARMS, CORE_ARMS, FIRST_SEEDS, MODULES, NEW_ATTACKS, REFERENCE_SEEDS, SCENARIOS, design_for
from .store import Results, code_hash, run_hash, sha256_file, unchanged, write_arrays, write_json, write_sealed

ROOT = Path(__file__).resolve().parent.parent
FROZEN = Path(__file__).with_name("frozen.json")
FOUR = ("N", "F", "M-drift", "M-per")
OTHERS = tuple(dict.fromkeys(f"new-{a}" for attacks in NEW_ATTACKS.values() for a in attacks))
JOBS = ("primary", "latency-0", "latency-10000", "detector-B2", "forest", "corrected", "further", "check") + OTHERS
SHARED = ("provenance-P1o", "provenance-P2", "accept-all", "horizon-5000", "horizon-15000")


def version_of(job) -> str:
    """The version of the stream that a job reads: "corrected", "new-<attack>" or nothing."""
    return job if job == "corrected" or job in OTHERS else ""


def arms_of(job) -> tuple:
    """The arms of the primary configuration that a job runs."""
    if version_of(job) or job == "further":
        return CONFIRMATORY_ARMS  # every hypothesis can be estimated
    return {"primary": CORE_ARMS, "check": ("N", "F"), "forest": ()}.get(job, FOUR)


def frozen_code() -> str | None:
    return json.loads(FROZEN.read_text("utf-8"))["code_sha256"] if FROZEN.exists() else None


def role(scenario) -> str:
    """SC3 for SC3, SYN-SC3 and SYN-SC3-small."""
    name = scenario.removeprefix("SYN-").removesuffix("-small") if scenario.startswith("SYN-") else scenario
    if name not in SCENARIOS:
        raise SystemExit(f"unknown scenario {scenario}")
    return name


def first_seed(scenario) -> int:
    return SCENARIOS[role(scenario)].first_seed


def permitted(job, scenario, seeds, store):
    """What the protocol allows; raises if a run is not part of the design or comes too early."""
    name, real = role(scenario), scenario in SCENARIOS
    if real == store.root.name.startswith("synthetic"):
        raise SystemExit("synthetic runs go to a programme whose name begins with 'synthetic', real runs never do")
    if (name in ("EC1", "EC2")) != (job == "check"):
        raise SystemExit("EC1 and EC2 are for the early check only, and it uses nothing else")
    if job == "corrected" and name not in ("SC1", "SC2", "SC3", "SC4"):
        raise SystemExit("only SC1 to SC4 exist on the corrected dataset")
    if bool(SCENARIOS[name].of) != (job == "further"):
        raise SystemExit("a further stream has the job further and no other, and nothing else has it")
    if job in OTHERS and job.removeprefix("new-") not in NEW_ATTACKS.get(name, ()):
        raise SystemExit(f"{name} has no version with this attack")
    if real and frozen_code() != code_hash():
        raise SystemExit("the code is not frozen, or it differs from the frozen code: no run on a real scenario")
    limit, why = REFERENCE_SEEDS, f"{job} uses the first {REFERENCE_SEEDS} seeds"
    if job == "check":
        limit, why = SCENARIOS[name].seeds, "the early check has 40 seeds"
        given = store.note("early-check")
        if given and not all((s := store.status(scenario, job, x)) and store.to_repeat(s) for x in seeds):
            raise SystemExit("the early check has given its verdict and is not repeated, except for runs whose files were damaged since")
        for note in () if given else store.earlier():
            if note["run_sha256"] == run_hash():
                raise SystemExit(f"this program has given the early check its verdict already, in {note['folder']}")
    elif job == "further":
        limit, why = SCENARIOS[name].seeds, f"a further stream has {SCENARIOS[name].seeds} seeds"
    elif job == "corrected":
        limit, why = FIRST_SEEDS, f"the corrected data have the first {FIRST_SEEDS} seeds"
    elif job == "primary":
        known = (store.note("seed-numbers") or {}).get(scenario)
        limit = known["n_final"] if known else FIRST_SEEDS
        why = "set by the seed rule" if known else "more only after the seed rule (rulelayer.programme seeds)"
    if job != "check":
        check = store.note("early-check")
        if not check or (check["verdict"] != "go" and not decision(check, check["verdict"])):
            raise SystemExit("before any run of the study comes the early check, and it must say go or the owner decide")
        if check["run_sha256"] != run_hash() and not amended(check):
            raise SystemExit("the early check was run by another version of the part that makes the runs. " + OTHER_VERSION)
    first = first_seed(scenario)
    if not (first <= min(seeds) and max(seeds) < first + limit):
        raise SystemExit(f"{job} of {scenario} has the seeds {first} to {first + limit - 1}: {why}")


def decision(check, verdict):
    """The owner's latest decision that covers this verdict of the early check, if there is one."""
    return next((d for d in reversed(check.get("owner_decisions", ())) if verdict in d["on_verdicts"]), None)


def amended(check) -> bool:
    """Did the owner amend the scenarios after a no-go (10.1), and is this the program with that amendment?
    A repair of the program later on is something else: then the check is repeated as well (9)."""
    said = [d for d in check.get("owner_decisions", ()) if d["scenarios_amended"] and d["run_sha256"] == run_hash()]
    return check["verdict"] == "no-go" and bool(said) and check["run_sha256"] != run_hash()


def has_card() -> bool:
    import torch

    return torch.cuda.is_available()


# ------------------------------------------------------------------ data
def load(scenario, version=""):
    if scenario.startswith("SYN-"):
        from .synthetic import counterpart

        stream, truth = counterpart(role(scenario), 10 if scenario.endswith("-small") else 1, version)
        return replace(stream, scenario=scenario), truth
    from . import scenarios

    try:
        return scenarios.load(scenario, version), scenarios.load_truth(scenario, version)
    except Exception as e:  # the archive is damaged: no fault of the run, which can start again when the file is right
        raise OSError(f"the files of {scenario} cannot be read: {type(e).__name__}: {e}") from e


def same_data(scenario, version, facts, labels_agree):
    """Stream, boundary and labels must be those of the manifest. If a file was changed, the run counts as
    interrupted: it has not failed, and it can run when the file is right again."""
    from .scenarios import recorded

    wanted = recorded(scenario, version) if scenario in SCENARIOS else facts
    if not labels_agree or any(facts[k] != wanted[k] for k in ("stream_sha256", "boundary")):
        raise OSError(f"the files of {scenario} are not those of the manifest")


def right_processor(job, scenario, used):
    """The second detector runs on the graphics card from the beginning to the end (6). If the card is lost,
    PyTorch goes on with the processor and says nothing; such a run counts as interrupted."""
    if len(set(used)) > 1 or scenario in SCENARIOS and (job == "detector-B2") != (set(used) == {"cuda"}):
        raise OSError(f"{job} of {scenario} did not run on its processor: {sorted(set(used))}")


def design_of(scenario, module="core"):
    d = design_for(role(scenario), module)
    if scenario.endswith("-small"):  # a tenth of every window, for tests of the whole path
        tenth = {k: getattr(d, k) // 10 for k in ("latency", "generation_rows", "validation_rows", "lag_rows", "cooldown_min",
                 "follow_up_rows", "replay_rows", "anchor_rows", "min_matured", "window")}  # fmt: skip
        d = replace(d, **tenth, update_steps=40, max_epochs=5, shap_explained=100, shap_background=20)
    return d


# ------------------------------------------------------------------ one run
def _plain(record) -> dict:
    """An arm's record as plain data: every rule, transaction, verdict and version."""
    rules = {u: e.rule for v in record.versions for u, e in v.base.items()}
    return {
        "arm": record.arm,
        "clocks_dropped": record.clocks_dropped,
        "rules": {u: {"class": r.cls, "conditions": [list(c) for c in r.conditions]} for u, r in rules.items()},
        "transactions": [
            {k: v for k, v in t.items() if k not in ("effects", "evidence", "notes", "renewed")}
            | {
                "effects": [[e.kind, e.group, e.uid, e.other] for e in t["effects"]],
                "notes": [list(n) for n in t["notes"]],
                "evidence": {u: [e.covered, e.correct, e.agreeing] for u, e in t["evidence"].items()},
            }
            for t in record.transactions
        ],
        "versions": [
            {"start": v.start, "transaction": v.transaction, "rules": {u: [e.state, e.confidence, e.streak, e.active_from] for u, e in v.base.items()}}
            for v in record.versions
        ],
    }  # fmt: skip


def compute(job, scenario, seed) -> tuple:
    """Returns the sealed content of a run and the hashes that show its isolation."""
    stream, truth = load(scenario, version_of(job))
    facts = {"stream_sha256": stream.fingerprint(), "boundary": int(truth.boundary)}
    same_data(scenario, version_of(job), facts, np.array_equal(truth.y, stream.y))
    if job == "forest":
        from .forest import run_forest
        from .outcomes import scores

        got = run_forest(stream, seed, design_of(scenario))
        hit, b = (got["score"] >= got["tau"]).astype(np.int8), truth.boundary
        regions = {g: scores(truth.y[s], hit[s], got["score"][s]) for g, s in (("pre", slice(0, b)), ("post", slice(b, None)))}
        return {"outcomes": {"forest": {"regions": regions, "tau": got["tau"], "seconds": got["seconds"]}},
                "arrays": {"score": got["score"]}}, facts  # fmt: skip

    from . import outcomes
    from .arms import Replay
    from .trajectory import record

    truth = replace(truth, repeated=outcomes.repeated_rows(stream))
    module = job if job in MODULES else "core"
    d = design_of(scenario, module)
    if job == "detector-B2" and scenario in SCENARIOS and not has_card():  # known before hours are lost
        raise OSError("the second detector needs the graphics card, and there is none at the moment")
    a = record(stream, seed, d)
    right_processor(job, scenario, [x.device for x in a.detectors])
    before = a.digest()
    leaves, failed = {}, {}
    core = Replay(stream, a, d, leaves)
    arms = arms_of(job)
    kept, results = {}, {}

    def go(name, replay, wanted, lam=None, records=None):
        """Arms of one module. An arm that fails is recorded; the others go on (8.6)."""
        results[name], done = {}, {}
        for arm in wanted:
            try:
                done[arm] = records[arm] if records else replay.run(arm)
                results[name][arm] = outcomes.evaluate(replay, done[arm], truth, lam)
            except Exception as e:
                if from_outside(e):
                    raise
                failed[f"{name}/{arm}"] = _message(e)
        if not records:
            kept[name] = {arm: _plain(r) for arm, r in done.items()}
        return done

    done = go("core", core, arms)
    if job == "primary":
        three = [x for x in ("F", "M-drift", "M-per") if x in done]
        for m in ("lambda-0.7", "lambda-0.9"):
            go(m, core, three, MODULES[m].changes["lam"], done)
            failed |= {f"{m}/{x}": f"not scored: core/{x} failed" for x in ("F", "M-drift", "M-per") if x not in done}
        results["reselected"] = outcomes.reselected(core, {x: done[x] for x in three}, truth, a.pre(stream.dev_x), stream.dev_y)
        if seed - first_seed(scenario) < REFERENCE_SEEDS:
            for m in SHARED:
                go(m, Replay(stream, a, design_of(scenario, m), leaves), MODULES[m].arms)
    results["detector"] = outcomes.detector_log(core, truth)
    facts |= {"device": a.detectors[0].device, "phase_a_sha256": before, "phase_a_sha256_after": a.digest(), "arms_failed": failed}
    if facts["phase_a_sha256_after"] != before:
        raise RuntimeError("integrity: an arm changed the recording of the detector")
    return {"outcomes": results, "arms": kept, "arrays": a.arrays(), "log": a.log}, facts


def from_outside(e) -> bool:
    """The computer stopped the run, not the code or the data: no memory (PyTorch says "bad allocation", too), no disk, a library that Windows could
    not load (it says so with an ImportError), or a graphics card that no longer answers. An assertion that
    fails on the card is an error of the code. (Every message of the card ends with a hint on assertions.)"""
    text = str(e).lower()
    card = any(x in text for x in ("cuda", "cudnn", "cublas")) and "assert triggered" not in text
    return isinstance(e, (MemoryError, OSError, ImportError)) or (isinstance(e, RuntimeError) and (card or any(x in text for x in ("memory", "bad allocation", "bad_alloc"))))


def _message(e) -> str:
    where = traceback.extract_tb(e.__traceback__)[-1]
    return f"{type(e).__name__} at {Path(where.filename).name}:{where.lineno}: {e}"[:500]


def versions() -> dict:
    from importlib.metadata import version

    names = ("numpy", "scipy", "scikit-learn", "river", "shap", "torch")
    return {n: version(n) for n in names} | {"python": platform.python_version(), "system": platform.platform()}


def one(job, scenario, seed, root) -> dict:
    """A run from beginning to end. Until it ends it stands on record as interrupted, so that a run
    that is cut off leaves a trace."""
    store, began = Results(root), time.perf_counter()
    if scenario in SCENARIOS and frozen_code() != code_hash():  # also in a worker that starts later
        raise SystemExit("the code was changed after the freeze: no run on a real scenario")
    if job != "check" and not store.note("early-check"):  # as if the folder was renamed while old workers go on
        raise SystemExit("no run of the study without the verdict of the early check")
    status = {"scenario": scenario, "job": job, "seed": seed, "code_sha256": code_hash(), "run_sha256": run_hash(), "versions": versions()}
    begun = {"state": "interrupted", "error": "under way, or cut off without an end", "files": {}, "finished": None}
    write_json(store.status_path(scenario, job, seed), status | begun)
    try:
        content, facts = compute(job, scenario, seed)
        if not unchanged():
            raise OSError("the program on the disk was changed while the run was under way")
        folder = store.sealed_path(scenario, job, seed)
        content["outcomes"]["cost"] = {"wall_seconds": time.perf_counter() - began, "cpu_seconds": time.process_time()}
        arrays = content.pop("arrays")
        for name, value in content.items():
            write_sealed(folder / f"{name}.json.gz", value)
        write_arrays(folder / "recording.npz", **arrays)
        files = {f: sha256_file(folder / f) for f in [f"{n}.json.gz" for n in content] + ["recording.npz"]}
        status |= {"state": "done", "error": None, "files": files} | facts
    except Exception as e:
        status |= {"state": "interrupted" if from_outside(e) else "failed", "error": _message(e), "files": {}}
    status["finished"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    write_json(store.status_path(scenario, job, seed), status)
    return status


# ------------------------------------------------------------------ many runs
ALL_AGAIN = "After a correction all runs are repeated, the early check included (protocol 9): rename this folder, for example study to study-before-1, and begin anew"
OTHER_VERSION = "If the owner amended the scenarios after a no-go, record it: programme decide \"...\" --amended. " + ALL_AGAIN


def pending(job, scenario, seeds, store) -> list:
    """Seeds that still have to run. A finished run whose files were damaged on the disk runs again: the same
    seed and code give the same recording, and the verification demands that they did."""
    out = []
    for seed in seeds:
        s = store.status(scenario, job, seed)
        if s and s["run_sha256"] != run_hash():
            raise SystemExit(f"{scenario} {job} {seed} was made by other code. Results of two versions are not mixed. " + ALL_AGAIN)
        if s and s["state"] == "done" and not store.intact(s):
            print(f"{scenario} {job} {seed}: finished, but its files are missing or damaged. It runs again and has to give the same recording")
            store.set_aside(scenario, job, seed)
            s = None
        if s and s["state"] == "failed":
            print(f"{scenario} {job} {seed}: failed, and is kept as failed ({s['error']})")
        if s and s["state"] == "interrupted":
            store.set_aside(scenario, job, seed)
        if not s or s["state"] == "interrupted":
            out.append(seed)
    return out


def _in_parallel(job, scenario, seeds, store, workers):
    """Runs the seeds side by side. If the computer kills a worker, which happens when memory runs out,
    the runs under way are cut off. They start again, with one worker fewer. On the graphics card every run
    has a process of its own, so that a card that stopped answering is not lost to the next run."""
    alone = {"max_tasks_per_child": 1} if job == "detector-B2" else {}
    while seeds:
        with ProcessPoolExecutor(min(workers, len(seeds)), **alone) as pool:
            try:
                for f in as_completed([pool.submit(one, job, scenario, s, store.root) for s in seeds]):
                    yield f.result()
                return
            except BrokenProcessPool:
                if workers == 1:
                    raise
        workers -= 1
        seeds = pending(job, scenario, seeds, store)
        print(f"{scenario} {job}: the computer stopped a worker. {len(seeds)} runs go on with {workers}", flush=True)


def many(job, scenario, seeds, root, workers=1, again=False) -> dict:
    store = Results(root)
    permitted(job, scenario, seeds, store)
    if again:
        if job != "check" or len(seeds) != SCENARIOS[role(scenario)].seeds:
            raise SystemExit("only the early check is repeated, with all its seeds and both streams")
        for seed in seeds:
            store.set_aside(scenario, job, seed)
    todo, count = pending(job, scenario, seeds, store), {"done": 0, "failed": 0, "interrupted": 0}
    print(f"{scenario} {job}: {len(seeds)} seeds, {len(todo)} to run", flush=True)
    if todo and job == "detector-B2" and scenario in SCENARIOS and not has_card():
        print(f"{scenario} {job}: left out. The second detector runs on the graphics card, and there is none at the moment", flush=True)
        return count
    if not todo:
        return count
    if workers == 1 and job != "detector-B2":
        results = (one(job, scenario, s, root) for s in todo)
    else:
        results = _in_parallel(job, scenario, todo, store, workers)
    for r in results:
        arms = f", arms failed: {r['arms_failed']}" if r.get("arms_failed") else ""
        print(f"{r['finished']} {scenario} {job} {r['seed']}: {r['state']}{' (' + r['error'] + ')' if r['error'] else ''}{arms}", flush=True)
    for seed in todo:
        count[store.status(scenario, job, seed)["state"]] += 1
    return count


def report_status(root):
    table = {}
    for s in Results(root).runs():
        cell = table.setdefault((s["scenario"], s["job"]), {"done": 0, "failed": 0, "interrupted": 0, "with failed arms": 0})
        cell[s["state"]] += 1
        cell["with failed arms"] += bool(s.get("arms_failed"))
    for (scenario, job), cell in sorted(table.items()):
        print(f"{scenario:22s} {job:14s} " + ", ".join(f"{k} {v}" for k, v in cell.items()))
    if not table:
        print("no runs")


def main(argv=None):
    p = argparse.ArgumentParser(prog="rulelayer.run")
    p.add_argument("job", choices=JOBS + ("status",))
    p.add_argument("scenario", nargs="?")
    p.add_argument("seeds", nargs="?")
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--programme", default="study")
    p.add_argument("--again", action="store_true")
    a = p.parse_args(argv)
    root = ROOT / "outputs" / a.programme
    if a.job == "status":
        return report_status(root)
    low, _, high = a.seeds.partition("-")
    many(a.job, a.scenario, list(range(int(low), int(high or low) + 1)), root, a.workers, a.again)


if __name__ == "__main__":
    sys.exit(main())
