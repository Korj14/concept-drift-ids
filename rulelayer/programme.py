"""The programme of the study in the order of the protocol (8.5, 9, 10): all runs, and what happens to
the sealed results.

    python -m rulelayer.programme run      [--programme study]   Stage 5: every run that is still missing
    python -m rulelayer.programme check    [--programme study]   verdict of the early check: one word
    python -m rulelayer.programme values   [--programme study]   its values, after a no-go only
    python -m rulelayer.programme seeds    [--programme study]   number of seeds of every scenario
    python -m rulelayer.programme verify   [--programme study]   Stage 6: integrity, isolation, completeness
    python -m rulelayer.programme analyse  [--programme study]   Stage 7: opens the results

`check` and `seeds` read sealed results and give out the verdict and the numbers of seeds, nothing
else. `analyse` refuses to work until `verify` has passed.

`run --part graphics` takes only the runs of the second detector, which need the graphics processor,
and `run --part processor` takes all others, so that both can go on side by side.
"""
import argparse
import gzip
import hashlib
import json
from datetime import datetime, timezone

import numpy as np

from . import analysis, blinded, claims, outcomes
from .analysis import POOLED
from .run import CORE_ARMS, ROOT, SHARED, design_of, frozen_code, many, role
from .settings import CONFIRMATORY_ARMS, FIRST_SEEDS, MAX_SEEDS, REFERENCE_SEEDS, SCENARIOS
from .store import Results, code_hash, read_arrays, without_nan, write_json

STUDY = ("SC1",) + POOLED
CHECK = ("EC1", "EC2")
OWN = ("latency-0", "latency-10000", "detector-B2", "forest")  # jobs with 10 runs of their own per scenario


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def names(store) -> dict:
    """{SC1: name of the scenario in this programme}. A programme called synthetic-... is a rehearsal
    with made-up streams, and with small ones if "small" is in its name."""
    made_up, small = store.root.name.startswith("synthetic"), "small" in store.root.name
    return {r: f"SYN-{r}{'-small' if small else ''}" if made_up else r for r in STUDY + CHECK}


def _sum(statuses) -> str:
    """One hash over the hashes of all sealed files."""
    lines = [f"{s['scenario']}/{s['job']}/{s['seed']} {s['state']} {f} {h}\n" for s in statuses for f, h in sorted(s["files"].items()) or [("", "")]]
    return hashlib.sha256("".join(lines).encode()).hexdigest()


def _sound(store, statuses) -> list:
    """Integrity and isolation of a set of runs. Returns what is wrong."""
    wrong = []
    if len({s["code_sha256"] for s in statuses}) > 1:
        wrong.append("the runs were made by more than one version of the code")
    if any(s["code_sha256"] != frozen_code() for s in statuses if s["scenario"] in SCENARIOS):
        wrong.append("a run was not made by the frozen code")
    for s in statuses:
        name = f"{s['scenario']} {s['job']} {s['seed']}"
        if s["state"] == "interrupted":
            wrong.append(f"{name}: interrupted, has to run again")
        elif s["state"] == "done":
            if not store.intact(s):
                wrong.append(f"{name}: files missing or changed")
            if s["job"] != "forest" and s["phase_a_sha256"] != s["phase_a_sha256_after"]:
                wrong.append(f"{name}: the recording of the detector was changed by an arm")
    return wrong


def _complete(store, scenario, job, seeds) -> tuple:
    have = {s["seed"]: s for s in store.runs(scenario, job)}
    return [have[x] for x in seeds if x in have], [x for x in seeds if x not in have]


def _seeds(scenario, n):
    first = SCENARIOS[role(scenario)].first_seed
    return list(range(first, first + n))


# ------------------------------------------------------------------ the early check (10.1)
def early_check(store) -> dict:
    if store.note("early-check"):
        raise SystemExit("the early check has given its verdict and is not repeated")
    name, streams, everything = names(store), {}, []
    for r in CHECK:
        runs, missing = _complete(store, name[r], "check", _seeds(name[r], FIRST_SEEDS))
        if missing:
            raise SystemExit(f"{name[r]}: {len(missing)} of {FIRST_SEEDS} runs are missing")
        everything += runs
    wrong = _sound(store, everything)
    if wrong:
        raise SystemExit("no verdict: " + "; ".join(wrong[:5]))
    for r in CHECK:
        good = [s for s in everything if s["scenario"] == name[r] and s["state"] == "done" and not s["arms_failed"]]
        table = _table([store.outcomes(s, "early check verdict") for s in good])
        streams[r] = _early_values(table) if good else (np.array([]), np.array([]))
    note = {"verdict": blinded.early_verdict(streams), "sealed_sha256": _sum(everything), "code_sha256": code_hash(), "given": _now()}
    write_json(store.root / "early-check.json", note)
    return note


def _table(opened):
    return analysis.outcomes_to_table([o["core"] for o in opened]) if opened else {}


def _early_values(table):
    gap = lambda g: table["N"][f"mcc {g}"] - table["F"][f"mcc {g}"]
    return gap("post") - gap("pre"), table["F"]["coverage pre"]


def early_values(store, reason="early check, after a no-go") -> dict:
    """The values of the early check: at once after a no-go, otherwise with the main results (10.1)."""
    name, out = names(store), {}
    for r in CHECK:
        good = [s for s in store.runs(name[r], "check") if s["state"] == "done" and not s["arms_failed"]]
        if not good:
            out[r] = {"H1": analysis.estimate([]), "F, coverage pre": analysis.estimate([])}
            continue
        table = _table([store.outcomes(s, reason) for s in good])
        out[r] = {"H1": analysis.estimate(_early_values(table)[0])} | {
            f"{a}, {k}": analysis.estimate(table[a][k]) for a in ("N", "F") for k in ("mcc pre", "mcc post", "coverage pre", "coverage post")
        }  # fmt: skip
    return out


# ------------------------------------------------------------------ the number of seeds (8.5)
def seed_numbers(store, n_max=MAX_SEEDS) -> dict:
    """Fixes n_final for every scenario whose first 40 seeds have ended. A number is never changed."""
    note = store.note("seed-numbers") or {}
    for r, scenario in names(store).items():
        if r in CHECK or scenario in note:
            continue
        runs, missing = _complete(store, scenario, "primary", _seeds(scenario, FIRST_SEEDS))
        if missing:
            continue
        wrong = _sound(store, runs)
        if wrong:
            raise SystemExit(f"{scenario}: no number: " + "; ".join(wrong[:5]))
        note[scenario] = _number(store, runs, n_max) | {"n_max": n_max, "given": _now()}
    write_json(store.root / "seed-numbers.json", note)
    return note


def _number(store, runs, n_max) -> dict:
    d = []
    for s in _usable(runs):
        regions = store.outcomes(s, "seed rule")["core"]
        d.append(regions["M-drift"]["regions"]["post"]["mcc"] - regions["M-per"]["regions"]["post"]["mcc"])
    if len(d) < 2:
        return {"n_final": n_max, "underpowered": True}
    return blinded.seeds_needed(d, n_max)


def _usable(runs) -> list:
    """Runs that count for the confirmatory contrasts (8.6)."""
    needed = {f"core/{a}" for a in CONFIRMATORY_ARMS}
    return [s for s in runs if s["state"] == "done" and not needed & set(s["arms_failed"])]


# ------------------------------------------------------------------ Stage 5
def run_everything(store, workers, n_max=MAX_SEEDS, part="all"):
    """The first 40 seeds, the runs of 10 seeds, the seed rule, the remaining seeds. It can be stopped
    at any time and started again. The second detector uses the graphics card, one run at a time: this
    part may run beside the others ("graphics" and "processor")."""
    for again in range(1 if part == "graphics" else 2):  # the second time with the numbers of seeds known
        for (scenario, job), seeds in planned(store).items():
            graphics = job == "detector-B2"
            if job != "check" and part in ("all", "graphics" if graphics else "processor"):
                many(job, scenario, seeds, store.root, 1 if graphics else workers)
        if part != "graphics":
            seed_numbers(store, n_max)


# ------------------------------------------------------------------ Stage 6
def planned(store) -> dict:
    """Every run of the design: {(scenario, job): seeds}."""
    numbers, out = store.note("seed-numbers") or {}, {}
    for r, scenario in names(store).items():
        if r in CHECK:
            out[scenario, "check"] = _seeds(scenario, FIRST_SEEDS)
            continue
        out[scenario, "primary"] = _seeds(scenario, numbers.get(scenario, {}).get("n_final", FIRST_SEEDS))
        for job in OWN + (("corrected",) if r in ("SC1", "SC2", "SC3", "SC4") else ()):
            out[scenario, job] = _seeds(scenario, REFERENCE_SEEDS)
    return out


def _expected_arms(status) -> dict:
    """{module: arms} that a finished run must hold."""
    job, first = status["job"], SCENARIOS[role(status["scenario"])].first_seed
    if job == "forest":
        return {}
    if job == "check":
        return {"core": ("N", "F")}
    if job != "primary":
        return {"core": ("N", "F", "M-drift", "M-per")}
    three = ("F", "M-drift", "M-per")
    out = {"core": CORE_ARMS, "lambda-0.7": three, "lambda-0.9": three}
    if status["seed"] - first < REFERENCE_SEEDS:
        out |= {m: ("M-drift", "M-per") if m not in ("provenance-P1o", "provenance-P2") else three for m in SHARED}
    return out


def _inside(store, status) -> list:
    """Checks of one run that need its sealed files. Returns names of what is wrong, never a value."""
    folder, wrong = store.sealed_path(status["scenario"], status["job"], status["seed"]), []
    with gzip.open(folder / "outcomes.json.gz") as f:
        got = json.load(f)
    for module, arms in _expected_arms(status).items():
        absent = [a for a in arms if a not in got.get(module, {}) and f"{module}/{a}" not in status["arms_failed"]]
        if absent:
            wrong.append(f"{module}: no outcome of {', '.join(absent)}")
    if status["job"] == "forest":
        return wrong + ([] if "forest" in got else ["no outcome"])
    from .store import hash_arrays

    arrays = read_arrays(folder / "recording.npz")
    if hash_arrays(np.array(sorted(arrays)), *(arrays[k] for k in sorted(arrays))) != status["phase_a_sha256"]:
        wrong.append("the stored recording is not the one that the arms read")
    with gzip.open(folder / "arms.json.gz") as f:
        kept = json.load(f)
    for module, arms in kept.items():
        d = design_of(status["scenario"], status["job"] if module == "core" and status["job"] in ("latency-0", "latency-10000", "detector-B2") else module)
        n = len(arrays["logit"])
        for arm, record in arms.items():
            starts = [v["start"] for v in record["versions"]]
            if starts != sorted(set(starts)):
                wrong.append(f"{module}/{arm}: versions out of order")
            for v in record["versions"][1:]:
                if v["start"] != record["transactions"][v["transaction"]]["completes"] + 1:
                    wrong.append(f"{module}/{arm}: a version acts before its evidence was complete")
            last = -1
            for t in record["transactions"]:
                due = t["clock"] + d.validation_rows + d.latency
                if t["completes"] != due or t["completed"] != (due < n) or t["clock"] < max(last, d.latency + d.generation_rows - 1):
                    wrong.append(f"{module}/{arm}: a transaction with wrong times")
                last = t["completes"]
    return wrong


def _streams(store, scenario, jobs) -> list:
    """Every run read the stream that the manifest records."""
    seen = {(s["job"] == "corrected"): set() for job in jobs for s in store.runs(scenario, job)}
    for job in jobs:
        for s in store.runs(scenario, job):
            if s["state"] == "done":
                seen[job == "corrected"].add(s["stream_sha256"])
    out = [f"{scenario}: runs read different data" for v in seen.values() if len(v) > 1]
    if scenario in SCENARIOS:
        from .scenarios import recorded_hash

        out += [f"{scenario}: the data are not those of the manifest" for c, v in seen.items() if v and v != {recorded_hash(scenario, c)}]
    return out


def verify(store) -> dict:
    """The verification record. It holds counts and names of faults, never a result."""
    plan, checks, files, everything = planned(store), {}, {}, []
    missing = []
    for (scenario, job), seeds in plan.items():
        runs, absent = _complete(store, scenario, job, seeds)
        everything += runs
        missing += [f"{scenario} {job}: {len(absent)} of {len(seeds)} missing"] if absent else []
    extra = {(s["scenario"], s["job"], s["seed"]) for s in store.runs()} - {(*k, x) for k, v in plan.items() for x in v}
    checks["every planned run has a record"] = missing
    checks["no run outside the plan"] = sorted(f"{a} {b} {c}" for a, b, c in extra)
    checks["one frozen code, files unchanged, recordings untouched"] = _sound(store, everything)
    checks["one set of library versions"] = [] if len({json.dumps(s["versions"], sort_keys=True) for s in everything}) <= 1 else ["several"]
    checks["the data are those of the manifest"] = [x for sc in names(store).values() for x in _streams(store, sc, sorted({j for s, j in plan if s == sc}))]
    numbers = store.note("seed-numbers") or {}
    checks["the numbers of seeds follow the rule"] = [
        sc for r, sc in names(store).items() if r not in CHECK and (
            sc not in numbers or numbers[sc] != numbers[sc] | _number(store, _complete(store, sc, "primary", _seeds(sc, FIRST_SEEDS))[0], numbers[sc]["n_max"]))
    ]  # fmt: skip
    early = store.note("early-check")
    order = [s for s in everything if s["job"] != "check" and early and s["finished"] and s["finished"] < early["given"]]
    checks["the early check came first"] = ["no verdict"] if not early else [f"{len(order)} runs are older"] if order else []
    if early and _sum([s for s in everything if s["job"] == "check"]) != early["sealed_sha256"]:
        checks["the early check came first"].append("its sealed files are not those of the verdict")
    inside = []
    if not checks["one frozen code, files unchanged, recordings untouched"]:
        for s in everything:
            if s["state"] == "done":
                inside += [f"{s['scenario']} {s['job']} {s['seed']}: {x}" for x in _inside(store, s)]
                files[f"{s['scenario']}/{s['job']}/{s['seed']}"] = s["files"]
    checks["inside every run: all arms, all times, the recording"] = inside
    record = {
        "passed": not any(checks.values()), "checks": checks, "made": _now(), "code_sha256": code_hash(),
        "runs": {k: sum(s["state"] == k for s in everything) for k in ("done", "failed", "interrupted")},
        "failed": [{k: s[k] for k in ("scenario", "job", "seed", "error")} for s in everything if s["state"] == "failed"],
        "arms_failed": [{"scenario": s["scenario"], "job": s["job"], "seed": s["seed"], "arms": s["arms_failed"]} for s in everything if s.get("arms_failed")],
        "sealed_sha256": _sum(everything), "files": files,
    }  # fmt: skip
    write_json(store.root / "verification.json", record)
    return record


# ------------------------------------------------------------------ Stage 7
def _numbers(o, prefix="") -> dict:
    """Every single number in an outcome, by its path. Lists are left out."""
    out = {}
    for k, v in o.items():
        if isinstance(v, dict):
            out |= _numbers(v, f"{prefix}{k}/")
        elif isinstance(v, (int, float)) and not isinstance(v, bool):
            out[prefix + k] = float(v)
    return out


def describe(runs: list, arm: str) -> dict:
    """Mean over seeds of every number of one arm, and the times of its rules (7)."""
    mine = [r[arm] for r in runs if arm in r]
    rows = [_numbers({k: v for k, v in o.items() if k != "seconds"}) for o in mine]
    keys = list(dict.fromkeys(k for r in rows for k in r))
    counts = lambda k: any(x in k for x in ("/occupancy/", "/moderator/", "/effects/"))  # an absent count is 0
    out = {"numbers": {k: analysis.estimate([r.get(k, 0.0 if counts("/" + k) else np.nan) for r in rows]) for k in keys}}
    out["cost"] = {k: analysis.estimate([o["seconds"][k] for o in mine]) for k in (mine[0]["seconds"] if mine else ())}
    spells = [s for o in mine for s in o["staleness"]["spells"]]
    known = [s for s in spells if s["invalid_known"]]
    # a rule with a twin in the rebuilt layer does not count as withdrawn (7)
    lag = [s["withdrawn_at"] - s["first_invalid"] for s in known if s["withdrawn_at"] is not None and s["reason"] != "renewed"]
    ended = [s for s in spells if s["reason"]]
    middle = lambda v: {"n": len(v), "median": float(np.median(v)), "quartiles": np.percentile(v, [25, 75]).tolist()} if v else {"n": 0}
    out["rules"] = {
        "active periods": len(spells),
        "rows to the first invalid window": middle([s["first_invalid"] - s["start"] for s in known]),
        "never known to be invalid": outcomes._share(len(spells) - len(known), len(spells)),
        "withdrawal lag": middle(lag),
        "invalid and never withdrawn": outcomes._share(len(known) - len(lag), len(known)),
        "reasons": {x: sum(s["reason"] == x for s in ended) for x in sorted({s["reason"] for s in ended})},
        "withdrawn although valid in the window before": {
            x: sum(s["reason"] == x and s["valid_before_withdrawal"] for s in ended)
            for x in sorted({s["reason"] for s in ended} - {"renewed"})
        },
    }  # fmt: skip
    return out


def _level(store, scenario, job, base: dict) -> tuple:
    """Runs of a job of its own, on the seeds that the primary runs have as well."""
    level = {s["seed"]: store.outcomes(s, "analysis") for s in store.runs(scenario, job) if s["state"] == "done"}
    seeds = sorted(set(level) & set(base))
    return [level[x] for x in seeds], [base[x] for x in seeds]


def one_scenario(store, scenario) -> dict:
    """Everything of protocol 8 that belongs to one scenario."""
    table = lambda opened, module="core": analysis.outcomes_to_table([o[module] for o in opened])
    n = store.note("seed-numbers")[scenario]
    runs = store.runs(scenario, "primary")
    opened = {s["seed"]: store.outcomes(s, "analysis") for s in runs if s["state"] == "done"}
    counted = [opened[s["seed"]] for s in _usable(runs)]
    core = [o["core"] for o in opened.values()]
    everyone = table(list(opened.values()))
    tests = analysis.analyse(table(counted), n["n_final"])
    out = {
        "tests": tests, "underpowered": n["underpowered"],
        "failed_seeds": [{"seed": s["seed"], "error": s["error"], "arms": s.get("arms_failed")} for s in runs if s["state"] == "failed" or s["arms_failed"]],
        "secondary": analysis.secondary(everyone),
        "trade_off": {a: analysis.trade_off([r for r in core if a in r and "F" in r], a) for a in CORE_ARMS if a != "F"},
        "moderator": {
            m: {a: analysis.moderator([o[m] for o in opened.values() if a in o.get(m, {})], a) for a in ("F", "M-drift", "M-per")}
            for m in ("core", "provenance-P1o", "provenance-P2")  # by origin of the rules
        },
        "arms": {a: describe(core, a) for a in CORE_ARMS},
        "by_seed": analysis.by_seed(table(counted), [s["seed"] for s in _usable(runs)]),
        "detector": {
            "updates": analysis.estimate([len(o["detector"]["updates"]) for o in opened.values()]),
            "initial rules": analysis.estimate([o["detector"]["admitted"] for o in opened.values()]),
            "first update after the boundary": analysis.estimate(
                [next((u["after_boundary"] for u in o["detector"]["updates"] if u["after_boundary"] >= 0), np.nan) for o in opened.values()]),
            "seconds": {k: analysis.estimate([o["detector"]["seconds"][k] for o in opened.values()]) for k in next(iter(opened.values()))["detector"]["seconds"]},
            "whole run": {k: analysis.estimate([o["cost"][k] for o in opened.values()]) for k in ("wall_seconds", "cpu_seconds")},
        },
    }  # fmt: skip
    # factors: each against its reference on the same seeds (6)
    first = [o for x, o in sorted(opened.items()) if x < SCENARIOS[role(scenario)].first_seed + REFERENCE_SEEDS and all(m in o for m in SHARED)]
    out["factors"] = {}
    if first:
        origin = table(first, "provenance-P1o")
        out["factors"]["provenance: P2 against P1 without fidelity"] = analysis.factor(table(first, "provenance-P2"), origin)
        out["factors"]["provenance: P1 without fidelity against P1"] = analysis.factor(origin, table(first))
        for m in ("accept-all", "horizon-5000", "horizon-15000"):
            out["factors"][m] = analysis.factor(table(first, m), table(first))
    for m in ("lambda-0.7", "lambda-0.9"):
        out["factors"][m] = analysis.factor(table(list(opened.values()), m), everyone)
    for job in ("latency-0", "latency-10000", "detector-B2", "corrected"):
        level, base = _level(store, scenario, job, opened)
        if level:
            out["factors"][job] = analysis.factor(table(level), table(base))
            if job == "corrected":
                out["corrected"] = analysis.corrected(table(level), table(base))
    out["thresholds chosen again"] = {
        lam: {a: analysis.estimate([o["reselected"][lam][a]["post"] if o["reselected"][lam][a]["post"] is not None else np.nan for o in opened.values() if a in o["reselected"][lam]])
              for a in ("F", "M-drift", "M-per")}
        | {f"{a} - F": analysis.estimate([o["reselected"][lam][a]["post"] - o["reselected"][lam]["F"]["post"] for o in opened.values() if {a, "F"} <= set(o["reselected"][lam])])
           for a in ("M-drift", "M-per")}
        for lam in ("0.5", "0.7", "0.9")
    }  # fmt: skip
    level, base = _level(store, scenario, "forest", opened)
    if level:
        forest = analysis.outcomes_table_of_forest([o["forest"] for o in level])
        out["forest"] = analysis.against_forest(table(base), forest)
        out["forest_scores"] = {k: analysis.estimate(v) for k, v in forest.items()}
    return out


def analyse_all(store) -> dict:
    """The whole of protocol 8. Fails with Sealed unless Stage 6 has passed."""
    name = names(store)
    each = {r: one_scenario(store, name[r]) for r in STUDY}
    tests = {r: e["tests"] for r, e in each.items()}
    pooled = analysis.programme(tests)
    rebuilt, rebuilt_before = analysis.synthesise_rebuild(each), analysis.synthesise_rebuild(each, analysis.POOLED_BEFORE)
    early = {"verdict": store.note("early-check")["verdict"], "values": early_values(store, "analysis")}
    out = {"scenarios": each, "synthesis": pooled, "rebuild": rebuilt, "rebuild without the second dataset": rebuilt_before,
           "early check": early, "made": _now(), "code_sha256": code_hash()}  # fmt: skip
    lines = ["# What the results say", "", "Written by the program, with the wordings of protocol 8.7.", ""]
    if store.root.name.startswith("synthetic"):
        lines += ["**Rehearsal on made-up streams. The names stand for made-up counterparts; nothing here is about a dataset.**", ""]
    lines += ["## Synthesis", ""]
    lines += [f"- {x}" for x in claims.headline(pooled["primary"], pooled["without the second dataset"], tests)]
    lines += [f"- {claims.rebuild(rebuilt['mcc'], claims.rebuild_extra(rebuilt), rebuilt_before['mcc'])}"]
    lines += [f"- {x}" for x in claims.left_out("M-drift against M-reb", rebuilt["mcc"]["left_out"])]
    ruled = [100 * each[s]["arms"]["M-drift"]["numbers"]["regions/post/coverage"]["mean"] for s in analysis.POOLED]
    lines += [f"- Share of rows decided by rules after the change, with signal-timed maintenance: {min(ruled):.1f}% to {max(ruled):.1f}% by scenario."]
    for r, e in each.items():
        lines += ["", f"## {r}", ""] + [f"- {x}" for x in claims.scenario(r, e["tests"])] + [f"- {x}" for x in claims.beside(e)]
    lines += ["", "## Early check", ""] + [f"- {x}" for x in claims.early_check(early["verdict"], early["values"])]
    out, gaps = without_nan(out)
    write_json(store.root / "results.json", out | {"values that could not be computed": gaps})
    (store.root / "claims.md").write_text("\n".join(lines) + "\n", "utf-8", newline="\n")
    return out


def main(argv=None):
    p = argparse.ArgumentParser(prog="rulelayer.programme")
    p.add_argument("step", choices=("run", "check", "values", "seeds", "verify", "analyse"))
    p.add_argument("--programme", default="study")
    p.add_argument("--n-max", type=int, default=MAX_SEEDS, help="only as fixed in Stage 4, never below 40")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--part", choices=("all", "processor", "graphics"), default="all")
    a = p.parse_args(argv)
    store, n_max = Results(ROOT / "outputs" / a.programme), max(a.n_max, FIRST_SEEDS)
    if a.step == "run":
        run_everything(store, a.workers, n_max, a.part)
    elif a.step == "check":
        print("early check:", early_check(store)["verdict"])
    elif a.step == "values":
        values = early_values(store)
        write_json(store.root / "early-check-values.json", values)
        print(json.dumps(values, indent=1))
    elif a.step == "seeds":
        for s, x in seed_numbers(store, n_max).items():
            print(f"{s}: {x['n_final']} seeds{', underpowered for equivalence' if x['underpowered'] else ''}")
    elif a.step == "verify":
        record = verify(store)
        for check, faults in record["checks"].items():
            print(f"{'ok   ' if not faults else 'FAULT'} {check}" + (f": {len(faults)}, first: {faults[0]}" if faults else ""))
        print("runs:", record["runs"], "| runs with failed arms:", len(record["arms_failed"]))
        print("PASSED" if record["passed"] else "NOT PASSED: the results stay sealed")
    else:
        analyse_all(store)
        print(f"written: {store.root / 'results.json'} and claims.md")


if __name__ == "__main__":
    main()
