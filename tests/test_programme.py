"""A whole study in miniature on made-up traffic: early check, runs, seed numbers, verification, analysis
(protocol 8.5, 9, 10). Then the same study with one thing damaged at a time: the verification or the
analysis must refuse it."""
import gzip
import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from rulelayer import blinded, programme, run
from rulelayer.store import READING, Results, Sealed, sha256_file, write_json, write_sealed

pytestmark = pytest.mark.xdist_group("programme")
SC, EC = "SYN-SC4-small", "SYN-EC1-small"
SOUND = "one frozen code, files unchanged, recordings untouched, no two runs alike"
INSIDE = "inside every run: all arms, their groups, all times, the recording"


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    """One scenario with 3 seeds instead of seven with 40 and more, one other attack, and two further streams
    (borrowed from SC7, because SC4 has none); no second detector (it needs a graphics card)."""
    with pytest.MonkeyPatch.context() as m:
        m.setattr(programme, "STUDY", ("SC4",))
        m.setattr(programme, "OWN", ("latency-0", "forest"))
        m.setattr(programme, "NEW_ATTACKS", {"SC4": ("slowloris",)})
        m.setattr(programme, "FURTHER", {"SC4": ("SC7-wed14", "SC7-thu15")})
        m.setattr(programme, "FURTHER_SEEDS", 2)
        for part in (programme, blinded):
            m.setattr(part, "FIRST_SEEDS", 3)
        for part in (programme, run):
            m.setattr(part, "REFERENCE_SEEDS", 1)
        store = Results(tmp_path_factory.mktemp("study") / "synthetic-small")
        for scenario, first in ((EC, 8000), ("SYN-EC2-small", 9000)):
            run.many("check", scenario, range(first, first + 3), store.root)
        note = programme.early_check(store)
        assert note["verdict"] == "no verdict"  # 3 of 40 seeds
        with pytest.raises(SystemExit, match="the owner decide"):
            programme.run_everything(store, 1, 3)
        programme.decide(store, "a test")
        programme.run_everything(store, 1, 3)
        yield store


@pytest.fixture
def copy(study, tmp_path):
    shutil.copytree(study.root, tmp_path / "synthetic-small")
    return Results(tmp_path / "synthetic-small")


def faults(store) -> dict:
    record = programme.verify(store)
    assert record["passed"] == (not any(record["checks"].values())) and record == json.loads((store.root / "verification.json").read_text("utf-8"))
    return {k: v for k, v in record["checks"].items() if v}


def reseal(store, seed, name, change, job="primary", scenario=SC):
    """Changes a sealed file and also its fingerprint on record: only the content gives it away."""
    path, status = store.sealed_path(scenario, job, seed) / f"{name}.json.gz", store.status(scenario, job, seed)
    with gzip.open(path) as f:
        value = json.load(f)
    change(value)
    write_sealed(path, value)
    status["files"][path.name] = sha256_file(path)
    write_json(store.status_path(scenario, job, seed), status)


def test_an_undamaged_study_passes_and_is_analysed(copy):
    with pytest.raises(Sealed):
        programme.analyse_all(copy)
    assert faults(copy) == {}
    out = programme.analyse_all(copy)
    e = out["scenarios"]["SC4"]
    assert e["tests"]["n"] == 3 and e["failed_seeds"] == [] and set(e["factors"]) >= {"latency-0", "accept-all", "lambda-0.9"}
    # RQ5 at every level of provenance and weight (8.3): the detector alone is part of these contrasts too
    assert all("M-drift - N, level" in e["factors"][m]["mcc"] and "H1" in e["factors"][m] for m in e["factors"] if m.startswith(("provenance", "lambda", "latency")))
    assert e["tests on the corrected data"]["n"] == 3 and set(e["corrected"]) == {"H1", "HR", "H2", "H3", "H5", "H2m", "H3m"}
    assert e["other attacks"]["slowloris"]["hypotheses"]["H2"]["version"]["n"] == 1
    assert e["tests"]["further"]["streams"] == ["SC7-wed14", "SC7-thu15"] and e["tests"]["further"]["hypotheses"]["H1"]["n"] == 2
    assert set(e["tests"]["across"]) == {"H1", "HR", "H2", "H3", "H5", "H2m", "H3m"} and "with the corrected data" in out["synthesis"]
    share = {k.split("/")[-1]: v["mean"] for k, v in e["arms"]["M-drift"]["numbers"].items() if k.startswith("staleness/occupancy_share/post/")}
    assert sum(share.values()) == pytest.approx(1)
    text = (copy.root / "claims.md").read_text("utf-8")
    assert text.index("## SC4") < text.index("## Synthesis") < text.index("## Early check")  # scenarios first (8.4)
    for words in ("Rehearsal on made-up streams", "Cost of rule authority after the change", "Gain of maintenance over frozen rules, MCC", "Gain of maintenance over frozen rules, class-balanced", "Rule-by-rule maintenance against rebuilding", "Withdrawal as the only group", "Division of the difference between maintained and",
                  "With slowloris as the new attack, 1 seeds", "Further streams: 2 of 2", "The same tests on the corrected data, 3 seeds", "Adjusted over all six", "on the corrected data: pattern none",
                  "adaptive random forest", "Corrected data, H1", "H1 has no synthesis", "no verdict"):  # fmt: skip
        assert words in text, words
    assert "nan" not in text.lower().replace("maintenan", "")


def lose(store, s, arms=None):
    """Makes a finished run one that failed, or one in which {module: arms} failed, as `run.one` would leave it."""
    folder, change = store.sealed_path(s["scenario"], s["job"], s["seed"]), {"state": "failed", "error": "made up", "files": {}}
    if arms is not None:
        path = folder / "outcomes.json.gz"
        with gzip.open(path) as f:
            value = json.load(f)
        for module, names in arms.items():
            for x in value[module].values() if module == "reselected" else [value[module]]:
                [x.pop(a, None) for a in names]
        write_sealed(path, value)
        change = {"files": s["files"] | {path.name: sha256_file(path)}, "arms_failed": {f"{m}/{a}": "made up" for m, names in arms.items() for a in names if m != "reselected"}}
    else:
        shutil.rmtree(folder)
    write_json(store.status_path(s["scenario"], s["job"], s["seed"]), s | change)


def without(store, scenario, job, arm=None, only=None):
    """The same study, as if an arm (of one module only, or of all), or the whole run, had failed in every seed of a job."""
    for s in store.runs(scenario, job):
        with gzip.open(store.sealed_path(scenario, job, s["seed"]) / "outcomes.json.gz") as f:
            value = json.load(f)
        has = lambda m: any(arm in x for x in value[m].values()) if m == "reselected" else arm in value[m]
        lose(store, s, {m: [arm] for m in value if m not in ("detector", "cost") and only in (None, m) and has(m)} if arm else None)


def opened(store):
    """The analysis, after a verification that really passes: a failure is expected and must not seal the results
    for good (8.6, 9). The numbers of seeds follow from the runs that are left."""
    (store.root / "seed-numbers.json").unlink()
    programme.seed_numbers(store, 3)
    assert faults(store) == {}
    return programme.analyse_all(store)


def test_arms_that_fail_while_they_run_pass_the_verification(copy, monkeypatch):
    """Real runs in which an arm breaks, in the replay or in its evaluation, each time another one."""
    from rulelayer import outcomes
    from rulelayer.arms import Replay

    replay, evaluate, broken = Replay.run, outcomes.evaluate, {}

    def bad_replay(self, arm):
        if arm in broken["replay"]:
            raise ValueError("made up")
        return replay(self, arm)

    def bad_evaluation(r, record, truth, lam=None):
        if record.arm in broken["evaluation"]:
            raise ValueError("made up")
        return evaluate(r, record, truth, lam)

    monkeypatch.setattr(Replay, "run", bad_replay)
    monkeypatch.setattr(outcomes, "evaluate", bad_evaluation)
    for seed, where, arms in ((4000, "replay", ("M-drift", "F")), (4001, "replay", ("M-per", "N", "K-re")), (4002, "evaluation", ("F", "M-per", "M-reb"))):
        broken |= {"replay": (), "evaluation": (), where: arms}
        shutil.rmtree(copy.sealed_path(SC, "primary", seed))
        status = run.one("primary", SC, seed, copy.root)
        assert status["state"] == "done" and {f"core/{a}" for a in arms} <= set(status["arms_failed"])
    assert "lambda-0.9/M-drift" in copy.status(SC, "primary", 4000)["arms_failed"]
    e = opened(copy)["scenarios"]["SC4"]
    assert e["tests"]["void"] and len(e["failed_seeds"]) == 3


FAILING = [(SC, "primary", a) for a in ("F", "N", "M-drift", "M-per", "M-reb", "M-lag", "M-lf", "K-re", None)] + [
    (SC, "corrected", "K-re"), (SC, "corrected", None), (SC, "new-slowloris", "F"), (SC, "new-slowloris", None),
    ("SYN-SC7-wed14-small", "further", "M-drift"), ("SYN-SC7-wed14-small", "further", None),
    (SC, "latency-0", "F"), (SC, "latency-0", None), (SC, "forest", None),
]  # fmt: skip


@pytest.mark.parametrize("scenario,job,arm", FAILING)
def test_what_fails_in_every_seed_does_not_stop_the_analysis(copy, scenario, job, arm):
    """After the results are opened, a repair of the program would make them unreadable (9). So nothing that
    can fail may stop the analysis: the scenario is void, or the version is missing, and the text says so."""
    without(copy, scenario, job, arm)
    out = opened(copy)
    text, e = (copy.root / "claims.md").read_text("utf-8"), out["scenarios"]["SC4"]
    assert "nan" not in text.lower().replace("maintenan", "")
    if job == "primary" and arm in ("M-reb", "M-lag", "M-lf"):  # no hypothesis needs them
        assert e["tests"]["n"] == 3 and len(e["failed_seeds"]) == 3
    elif job == "primary":
        assert e["tests"]["void"] and e["tests"]["n"] == 0 and "The tests are void" in text and len(e["failed_seeds"]) == 3
    if job == "corrected":
        assert "The corrected data have no usable run." in text and "No usable run on the corrected data: SC4." in text
    if job == "new-slowloris":
        assert "With slowloris as the new attack: no usable run." in text
    if job == "further":
        assert "Without any: SC7-wed14." in text


@pytest.mark.parametrize("module,arm", [("accept-all", "M-drift"), ("provenance-P2", "F"), ("provenance-P1o", "M-per"), ("lambda-0.9", "F"), ("horizon-5000", "M-per")])
def test_an_arm_that_fails_in_one_module_leaves_the_rest(copy, module, arm):
    without(copy, SC, "primary", arm, module)
    e = opened(copy)["scenarios"]["SC4"]
    assert e["tests"]["n"] == 3 and not e["tests"]["void"]


@pytest.mark.parametrize("draw", range(8))
def test_no_mixture_of_failures_stops_the_analysis(copy, draw):
    """Runs, arms and single modules fail at random, few or many of them, in every kind of run at once."""
    r = np.random.default_rng(draw)
    share = (0.1, 0.3, 0.6, 0.9)[draw % 4]
    for s in [s for s in copy.runs() if s["job"] != "check" and r.random() < share]:
        if s["job"] == "forest" or r.random() < 0.3:
            lose(copy, s)
            continue
        with gzip.open(copy.sealed_path(s["scenario"], s["job"], s["seed"]) / "outcomes.json.gz") as f:
            value = json.load(f)
        modules = [m for m in value if m not in ("detector", "cost", "reselected") and r.random() < 0.5]
        lose(copy, s, {m: [str(a) for a in r.permutation(sorted(value[m]))[: r.integers(1, 4)]] for m in modules})
    opened(copy)
    text = (copy.root / "claims.md").read_text("utf-8")
    assert "nan" not in text.lower().replace("maintenan", "") and "None" not in text
    assert "## Synthesis" in text and "## Early check" in text


def test_the_part_that_makes_the_runs_must_be_the_same(copy, monkeypatch):
    assert faults(copy) == {}
    monkeypatch.setattr(programme, "run_hash", lambda: "changed after the runs")
    assert "the part of this program that makes the runs is not the one that made them" in faults(copy)[SOUND]
    with pytest.raises(Sealed):
        programme.analyse_all(copy)


def test_the_part_that_reads_can_be_corrected_in_the_open(copy, monkeypatch):
    """An error found in the analysis after the runs must not seal them for good (9): the program is verified again,
    the report names both programs, and the report of the program with the error is kept."""
    assert faults(copy) == {}
    programme.analyse_all(copy)
    first, made_by = (copy.root / "claims.md").read_text("utf-8"), programme.code_hash()
    assert f"This report was written by the program {made_by[:8]}." in first and "The runs were made by" not in first
    monkeypatch.setattr(programme, "code_hash", lambda: "corrected-later")
    with pytest.raises(Sealed, match="not the one that was verified"):
        programme.analyse_all(copy)
    assert faults(copy) == {}
    programme.analyse_all(copy)
    text = (copy.root / "claims.md").read_text("utf-8")
    assert "written by the program correcte." in text and f"The runs were made by {made_by[:8]}." in text and "for the reason in the decision log" in text
    kept = copy.root / f"earlier-{made_by[:8]}-claims.md"
    assert kept.read_text("utf-8") == first and f"is kept: {kept.name}." in text and (copy.root / f"earlier-{made_by[:8]}-results.json").exists()


def test_an_update_of_the_operating_system_is_reported_and_no_fault(copy):
    s = copy.status(SC, "primary", 4000)
    write_json(copy.status_path(SC, "primary", 4000), s | {"versions": s["versions"] | {"system": "another Windows"}})
    assert faults(copy) == {} and "another Windows" in programme.verify(copy)["systems"]
    programme.analyse_all(copy)
    assert "The operating system changed in the course of the runs: " in (copy.root / "claims.md").read_text("utf-8")
    write_json(copy.status_path(SC, "primary", 4000), s | {"versions": s["versions"] | {"torch": "0.0.1"}})
    assert faults(copy)["one set of library versions"] == ["several"]


def test_runs_on_real_streams_are_read_by_the_frozen_program_only(monkeypatch):
    status = {"scenario": "SC1", "job": "primary", "seed": 1000, "state": "failed", "code_sha256": "x", "run_sha256": programme.run_hash()}
    monkeypatch.setattr(programme, "frozen_code", lambda: "another")
    assert programme._sound(None, [status]) == ["this program is not the frozen one"]
    monkeypatch.setattr(programme, "frozen_code", programme.code_hash)
    assert programme._sound(None, [status]) == []


def test_no_part_that_makes_the_runs_uses_a_part_that_reads_them():
    """Otherwise the hash of the first part (store.run_hash) would miss a change that touches the runs."""
    import ast

    folder, todo, seen = Path(programme.__file__).parent, ["run"], set()
    while todo:
        name = todo.pop()
        if name in seen or not (folder / f"{name}.py").exists():
            continue
        seen.add(name)
        for x in ast.walk(ast.parse((folder / f"{name}.py").read_text("utf-8"))):
            if isinstance(x, ast.ImportFrom) and x.level:  # from .stats import ..., from . import stats
                todo += [x.module] if x.module else [a.name for a in x.names]
            elif isinstance(x, (ast.Import, ast.ImportFrom)):
                names = [x.module] if isinstance(x, ast.ImportFrom) else [a.name for a in x.names]
                assert not any(n.startswith("rulelayer") for n in names)
    assert {"arms", "detector", "forest", "lifecycle", "outcomes", "settings", "trajectory"} <= seen
    every = {f.stem for f in folder.glob("*.py")} - {"__init__"}
    assert not seen & {f.removesuffix(".py") for f in READING} and every - seen == {f.removesuffix(".py") for f in READING}


def test_nothing_may_change_after_the_verification(copy):
    assert faults(copy) == {}
    path, status = copy.status_path(SC, "primary", 4001), copy.status(SC, "primary", 4001)
    write_json(path, status | {"arms_failed": {"core/K-wd": "x"}})  # would silently leave out the seed
    with pytest.raises(Sealed, match="has changed since the verification"):
        programme.analyse_all(copy)
    write_json(path, status)
    programme.analyse_all(copy)
    note = copy.note("seed-numbers")
    write_json(copy.root / "seed-numbers.json", {SC: note[SC] | {"underpowered": not note[SC]["underpowered"]}})
    with pytest.raises(Sealed, match="has changed since the verification"):
        programme.analyse_all(copy)


def test_verdict_and_seed_numbers_are_computed_again(copy):
    early, numbers = copy.note("early-check"), copy.note("seed-numbers")
    write_json(copy.root / "early-check.json", early | {"verdict": "go"})
    assert faults(copy) == {"the verdict of the early check follows from its runs": ["another verdict"]}
    write_json(copy.root / "early-check.json", {k: v for k, v in early.items() if k != "owner_decisions"})
    assert faults(copy) == {"the early check came first": ["no verdict, and no decision of the owner on record"]}
    write_json(copy.root / "early-check.json", early)
    write_json(copy.root / "seed-numbers.json", {SC: numbers[SC] | {"underpowered": not numbers[SC]["underpowered"]}})
    assert faults(copy) == {"the numbers of seeds follow the rule": [SC]}
    write_json(copy.root / "seed-numbers.json", numbers | {"SYN-SC3-small": numbers[SC] | {"n_max": 120}})
    assert "one upper limit for the numbers of seeds" in faults(copy)
    with pytest.raises(SystemExit, match="another upper limit"):
        programme.seed_numbers(copy, 3)


def test_a_seed_that_is_a_copy_of_another_is_found(copy):
    old, new = (copy.sealed_path(SC, "primary", s) for s in (4000, 4001))
    shutil.rmtree(new), shutil.copytree(old, new)
    write_json(copy.status_path(SC, "primary", 4001), copy.status(SC, "primary", 4000) | {"seed": 4001})
    assert faults(copy)[SOUND] == [f"{SC} primary 4001: the same recording as seed 4000", f"{SC} primary 4001: the same outcomes as seed 4000"]


def test_copied_outcomes_are_found_beside_an_own_recording(copy):
    old, new = (copy.sealed_path(SC, "primary", s) / "outcomes.json.gz" for s in (4000, 4001))
    shutil.copyfile(old, new)
    s = copy.status(SC, "primary", 4001)
    write_json(copy.status_path(SC, "primary", 4001), s | {"files": s["files"] | {new.name: sha256_file(new)}})
    assert f"{SC} primary 4001: the same outcomes as seed 4000" in faults(copy)[SOUND]


def test_runs_of_one_detector_on_two_kinds_of_processor_are_found(copy):
    s = copy.status(SC, "primary", 4001)
    assert s["device"] == "cpu" and s["boundary"] == 4000
    write_json(copy.status_path(SC, "primary", 4001), s | {"device": "cuda"})
    assert faults(copy) == {"each detector ran on one kind of processor": ["several"]}


def test_scenarios_may_be_amended_after_a_no_go(copy, monkeypatch):
    """The amendment changes the part that makes the runs (10.1). The runs of the check keep their version."""
    early = copy.note("early-check")
    for s in copy.runs():
        if s["job"] == "check":
            write_json(copy.status_path(s["scenario"], "check", s["seed"]), s | {"run_sha256": "before", "code_sha256": "before the amendment"})
    checked = [s for s in copy.runs() if s["job"] == "check"]
    monkeypatch.setattr(programme, "_verdict", lambda *a: "no-go")
    said = early["owner_decisions"][0] | {"on_verdicts": ["no-go"], "scenarios_amended": True, "text": "SC8 is added."}
    amended = {k: v for k, v in early.items() if k != "owner_decisions"} | {
        "verdict": "no-go", "run_sha256": "before", "code_sha256": "before the amendment", "sealed_sha256": programme._sum(sorted(checked, key=lambda s: s["seed"]))}  # fmt: skip
    write_json(copy.root / "early-check.json", amended)
    assert "the runs were made by more than one version of the code" in faults(copy)[SOUND]
    with pytest.raises(SystemExit, match="record it: programme decide"):  # the flag was forgotten
        programme.decide(copy, "SC8 is added.")
    programme.decide(copy, "SC8 is added.", scenarios_amended=True)
    programme.decide(copy, "It is reported as exploratory.")  # a remark takes nothing back
    assert faults(copy) == {}
    programme.analyse_all(copy)
    text = (copy.root / "claims.md").read_text("utf-8")
    assert "After its verdict the scenarios were amended, with knowledge of its values." in text and "The runs were made by" not in text
    assert "on the verdict no-go: SC8 is added." in text and "on the verdict no-go: It is reported as exploratory." in text
    # not without this decision, not after a "go", not if the note names another version, not after a later repair
    for change in ({"owner_decisions": []}, {"owner_decisions": [said | {"scenarios_amended": False}]}, {"verdict": "go"}, {"run_sha256": "another"},
                   {"owner_decisions": [said | {"run_sha256": "the amended program, repaired since"}]}):  # fmt: skip
        write_json(copy.root / "early-check.json", amended | {"owner_decisions": [said]} | change)
        assert "the runs were made by more than one version of the code" in faults(copy)[SOUND]


def test_what_the_owner_can_decide(copy, monkeypatch):
    early = copy.note("early-check")
    refused = lambda *a, **k: pytest.raises(SystemExit, programme.decide, copy, *a, **k)
    refused(""), refused("x", scenarios_amended=True)  # no words; no no-go
    write_json(copy.root / "early-check.json", early | {"verdict": "go"})
    refused("x")
    write_json(copy.root / "early-check.json", early | {"verdict": "no-go"})
    refused("x", scenarios_amended=True)  # the program is still the one that ran the check
    assert "no-go" in programme.decide(copy, "as it is")["on_verdicts"]
    monkeypatch.setattr(programme, "run_hash", lambda: "repaired after runs of the study")
    refused("x", scenarios_amended=True)
    assert [d["text"] for d in copy.note("early-check")["owner_decisions"]] == ["a test", "as it is"]


def test_a_note_never_bears_the_name_of_another_program(copy, monkeypatch):
    """The program is exchanged on the disk while an old process is still at work."""
    before = copy.note("seed-numbers")
    monkeypatch.setattr(programme, "unchanged", lambda *a: False), monkeypatch.setattr(programme, "code_hash", lambda: "new on the disk")
    for step in (lambda: programme.seed_numbers(copy, 3), lambda: programme.verify(copy), lambda: programme.decide(copy, "x")):
        with pytest.raises(SystemExit, match="start it again"):
            step()
    assert copy.note("seed-numbers") == before and not copy.note("verification")["passed"]


def test_an_earlier_set_of_runs_is_named_with_its_verdict(copy):
    assert faults(copy) == {}
    old = copy.note("early-check") | {"verdict": "go", "run_sha256": "with the error", "code_sha256": "0123456789"}
    said = {"on_verdicts": ["no-go"], "scenarios_amended": True, "text": "SC8 is added", "given": "2026-12-26"}
    old |= {"verdict": "no-go", "given": "2026-12-25T01:00:00", "owner_decisions": [said]}
    write_json(copy.root.with_name(copy.root.name + "-before-1") / "early-check.json", old)
    programme.analyse_all(copy)
    text = (copy.root / "claims.md").read_text("utf-8")
    assert "An earlier set of runs is kept in synthetic-small-before-1. Its early check, run by the program 01234567, gave the verdict no-go." in text
    # every report says that scenarios were amended with knowledge of the values (10.1), also after a repair
    assert "After that verdict the scenarios were amended, with knowledge of its values." in text and "on the verdict no-go: SC8 is added." in text
    assert "What was changed in the program afterwards was changed with that possibility." in text  # also if nobody recorded an amendment


def test_a_report_never_bears_the_name_of_another_program(copy, monkeypatch):
    assert faults(copy) == {}
    programme.analyse_all(copy)
    before = (copy.root / "claims.md").read_text("utf-8")
    monkeypatch.setattr(programme, "unchanged", lambda *a: False)
    with pytest.raises(SystemExit, match="start it again"):
        programme.analyse_all(copy)
    assert (copy.root / "claims.md").read_text("utf-8") == before and not list(copy.root.glob("earlier-*"))


def test_a_damaged_run_may_be_repeated_if_the_detector_does_the_same(copy):
    path, now = copy.status_path(SC, "primary", 4002), copy.status(SC, "primary", 4002)
    write_json(path.with_name("attempt-1-4002.json"), now)
    assert faults(copy) == {}
    programme.analyse_all(copy)
    assert "Finished runs repeated because their files had been damaged on the disk: 1. The detector did the same again." in (copy.root / "claims.md").read_text("utf-8")
    write_json(path.with_name("attempt-1-4002.json"), now | {"phase_a_sha256": "another"})
    assert faults(copy) == {"nothing but interrupted runs was set aside": [f"{SC} primary 4002: done"]}


def test_a_damaged_run_of_the_early_check_is_repeated_after_the_verdict(copy, monkeypatch):
    assert faults(copy) == {}
    hurt = copy.sealed_path(EC, "check", 8001) / "outcomes.json.gz"
    hurt.write_bytes(bytes(hurt.stat().st_size))
    assert faults(copy)[SOUND] == [f"{EC} check 8001: files missing or changed"]
    with pytest.raises(SystemExit, match="not repeated, except"):
        run.many("check", EC, [8000, 8001], copy.root)
    programme.run_everything(copy, 1, 3)
    assert faults(copy) == {} and [(s["seed"], s["state"]) for s in copy.attempts()] == [(8001, "done")]
    programme.analyse_all(copy)
    assert "Finished runs repeated because their files had been damaged on the disk: 1." in (copy.root / "claims.md").read_text("utf-8")
    # another recording is another run, and so are changed outcomes without a repetition on record
    path, now = copy.status_path(EC, "check", 8001), copy.status(EC, "check", 8001)
    write_json(path, now | {"phase_a_sha256": "x", "phase_a_sha256_after": "x"})
    assert faults(copy)["the early check came first"] == ["its sealed files are not those of the verdict"]
    write_json(path, now)
    reseal(copy, 8002, "outcomes", lambda v: v.update(more=1), "check", EC)
    assert faults(copy) == {"the early check came first": ["its sealed files are not those of the verdict"]}


def test_a_lost_record_of_the_early_check_is_made_again(copy):
    copy.status_path(EC, "check", 8001).unlink()
    assert faults(copy)["every planned run has a record"] == [f"{EC} check: 1 of 3 missing"]
    programme.run_everything(copy, 1, 3)
    assert faults(copy) == {} and [(s["seed"], s["state"]) for s in copy.attempts()] == [(8001, "interrupted")]


def test_a_repetition_of_the_check_before_its_verdict_is_not_called_damage(copy):
    for seed, change in ((8001, {}), (8002, {"state": "failed", "error": "an error since corrected"})):
        s = copy.status(EC, "check", seed)
        write_json(copy.status_path(EC, "check", seed).with_name(f"attempt-1-{seed}.json"), s | change | {"files": {"outcomes.json.gz": "other"}})
    assert faults(copy) == {}
    programme.analyse_all(copy)
    text = (copy.root / "claims.md").read_text("utf-8")
    assert "set aside and run again before it gave its verdict: 2, of which 1 had failed." in text and "damaged on the disk" not in text


def test_a_repeated_run_must_fail_where_it_failed_before(copy):
    s = copy.status(SC, "primary", 4001)
    write_json(copy.status_path(SC, "primary", 4001).with_name("attempt-1-4001.json"), s)
    assert faults(copy) == {}
    write_json(copy.status_path(SC, "primary", 4001).with_name("attempt-1-4001.json"), s | {"arms_failed": {"core/F": "an error"}})
    assert faults(copy) == {"nothing but interrupted runs was set aside": [f"{SC} primary 4001: done"]}


def test_the_check_comes_before_the_runs_of_the_study(copy):
    (copy.root / "early-check.json").unlink()
    with pytest.raises(SystemExit, match="holds runs of the study already"):
        programme.early_check(copy)


def test_a_raised_number_of_seeds_is_run_at_once(copy, monkeypatch):
    """Nothing is left to run when the program starts, but then the corrected rule asks for more."""
    monkeypatch.setattr(programme, "code_hash", lambda: "corrected-later")
    monkeypatch.setattr(programme, "_number", lambda *a: {"n_final": 4, "underpowered": False})
    asked = []
    monkeypatch.setattr(programme, "many", lambda job, scenario, seeds, *a: asked.append((job, max(seeds))) or {"done": 0})
    programme.run_everything(copy, 1, 3)
    assert ("primary", 4002) in asked and ("primary", 4003) in asked


def test_a_night_with_an_interruption_goes_on_by_itself(copy, monkeypatch):
    """One of the first seeds is interrupted: the other scenarios go on, it runs again, and then gets its number."""
    path, now, calls = copy.status_path(SC, "primary", 4001), copy.status(SC, "primary", 4001), []
    write_json(path, now | {"state": "interrupted"})
    (copy.root / "seed-numbers.json").unlink()

    def many(job, scenario, seeds, root, workers):
        s = copy.status(scenario, job, 4001) if (scenario, job) == (SC, "primary") else None
        again = bool(s) and s["state"] == "interrupted" and len(calls) > 0
        calls.append((scenario, job))
        if again:
            write_json(path, now)
        return {"done": int(again), "failed": 0, "interrupted": int(bool(s) and s["state"] == "interrupted" and not again)}

    monkeypatch.setattr(programme, "many", many)
    programme.run_everything(copy, 1, 3)
    assert copy.note("seed-numbers")[SC]["n_final"] == 3 and faults(copy) == {}


def test_a_stray_word_on_the_command_line_is_refused(monkeypatch):
    monkeypatch.setattr(programme, "run_everything", lambda *a: pytest.fail("the wrong folder"))
    for line in (["run", "synthetic-rehearsal"], ["run", "--amended"]):
        with pytest.raises(SystemExit):
            programme.main(line)


def test_a_corrected_seed_rule_never_loses_a_run(copy, monkeypatch):
    """After a correction of the rule the runs stand (9). A smaller number changes nothing, a larger one asks for more."""
    note = copy.note("seed-numbers")
    assert faults(copy) == {} and note[SC]["code_sha256"] == programme.code_hash()
    monkeypatch.setattr(programme, "code_hash", lambda: "corrected-later")
    monkeypatch.setattr(programme, "_number", lambda *a: {"n_final": 2, "underpowered": False})
    assert faults(copy) == {"the numbers of seeds follow the rule": [SC]}  # the rule has to be applied again, in the open
    kept = programme.seed_numbers(copy, 3)[SC]
    assert (kept["n_final"], kept["by the corrected rule"], kept["earlier"]) == (3, 2, note[SC]) and faults(copy) == {}
    programme.analyse_all(copy)
    said = f"{SC}: the seed rule was corrected. Its versions asked, one after the other, for 3, 2 seeds; 3 were run."
    assert said in (copy.root / "claims.md").read_text("utf-8")
    monkeypatch.setattr(programme, "code_hash", lambda: "one more word corrected")  # the sentence must not get lost
    programme.seed_numbers(copy, 3)
    assert faults(copy) == {}
    programme.analyse_all(copy)
    assert "for 3, 2, 2 seeds; 3 were run." in (copy.root / "claims.md").read_text("utf-8")
    write_json(copy.root / "seed-numbers.json", {SC: kept | {"n_final": 4}})
    assert "the numbers of seeds follow the rule" in faults(copy)  # nobody may add seeds in this way
    write_json(copy.root / "seed-numbers.json", note)
    monkeypatch.setattr(programme, "_number", lambda *a: {"n_final": 4, "underpowered": False})
    assert programme.seed_numbers(copy, 3)[SC]["n_final"] == 4
    assert faults(copy) == {"every planned run has a record": [f"{SC} primary: 1 of 4 missing"]}


def test_a_corrected_verdict_needs_the_decision_of_the_owner(copy, monkeypatch):
    early = copy.note("early-check")
    monkeypatch.setattr(programme, "_verdict", lambda *a: "go")
    assert faults(copy) == {"the verdict of the early check follows from its runs": ["another verdict"]}  # the same program cannot say two things
    monkeypatch.setattr(programme, "code_hash", lambda: "corrected-later")
    # the decision on the first verdict does not cover the second one, and it is asked for before more is run
    assert faults(copy) == {"the verdict of the early check follows from its runs": ["another verdict"]}
    with pytest.raises(SystemExit, match="first the owner decides"):
        programme.run_everything(copy, 1, 3)
    assert programme.decide(copy, "The runs go on")["on_verdicts"] == ["go", "no verdict"]
    assert faults(copy) == {}
    # corrected before the owner had decided anything: one decision covers both
    write_json(copy.root / "early-check.json", {k: v for k, v in early.items() if k != "owner_decisions"})
    programme.decide(copy, "The runs go on")
    assert faults(copy) == {}
    programme.analyse_all(copy)
    text = (copy.root / "claims.md").read_text("utf-8")
    assert "The corrected program gives the early check the verdict go in the place of no verdict." in text and "on the verdict no verdict and the corrected verdict go: The runs go on." in text


def test_a_failed_run_that_was_replaced_is_found(copy):
    path = copy.status_path(SC, "primary", 4002)
    write_json(path.with_name("attempt-1-4002.json"), copy.status(SC, "primary", 4002) | {"state": "interrupted"})
    assert faults(copy) == {}  # an interrupted run may start again
    write_json(path.with_name("attempt-1-4002.json"), copy.status(SC, "primary", 4002) | {"state": "failed", "files": {}})
    assert faults(copy) == {"nothing but interrupted runs was set aside": [f"{SC} primary 4002: failed"]}


def test_missing_and_altered_files_are_found_and_nothing_is_opened(copy):
    """The altered file belongs to the first seeds, from which the seed rule has to be computed again."""
    write_json(copy.root / "verification.json", {"passed": True, "files": {}})  # an old record must not survive
    write_sealed(copy.sealed_path(SC, "primary", 4000) / "outcomes.json.gz", {"core": {}})
    found = faults(copy)
    assert found[SOUND] == [f"{SC} primary 4000: files missing or changed"] and "not checked" in found["the numbers of seeds follow the rule"][0]
    write_json(copy.status_path(SC, "primary", 4000), copy.status(SC, "primary", 4000) | {"files": {}})  # a record without fingerprints
    assert faults(copy)[SOUND] == [f"{SC} primary 4000: files missing or changed"]


def test_faults_inside_the_arms_are_found(copy):
    drift = copy.sealed_path(SC, "primary", 4000) / "arms.json.gz"
    with gzip.open(drift) as f:
        assert json.load(f)["core"]["M-drift"]["transactions"]  # else the changes below would test nothing

    def one_after_another(change, words):
        kept = drift.read_bytes(), copy.status(SC, "primary", 4000)
        reseal(copy, 4000, "arms", change)
        got = faults(copy)
        assert set(got) == {INSIDE} and any(words in x for x in got[INSIDE]), got
        drift.write_bytes(kept[0]), write_json(copy.status_path(SC, "primary", 4000), kept[1])

    one_after_another(lambda v: v["core"]["K-wd"]["transactions"][0]["effects"].append(["new_addition", "add", "x", None]), "a group that is switched off")
    one_after_another(lambda v: v["core"]["K-wd"].update(transactions=[], versions=v["core"]["K-wd"]["versions"][:1]), "K-wd: not the opportunities of M-drift")
    one_after_another(lambda v: v["core"]["F"]["versions"][0].update(start=700), "F: versions out of order")
    one_after_another(lambda v: v["core"]["F"].update(transactions=v["core"]["M-per"]["transactions"]), "F: maintained, although it never is")
    assert faults(copy) == {}
