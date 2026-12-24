"""A whole study in miniature on made-up traffic: early check, runs, seed numbers, verification, analysis
(protocol 8.5, 9, 10). Then the same study with one thing damaged at a time: the verification or the
analysis must refuse it."""
import gzip
import json
import shutil

import pytest

from rulelayer import blinded, programme, run
from rulelayer.store import Results, Sealed, sha256_file, write_json, write_sealed

pytestmark = pytest.mark.xdist_group("programme")
SC, EC = "SYN-SC2-small", "SYN-EC1-small"
SOUND = "one frozen code, files unchanged, recordings untouched, no two runs alike"
INSIDE = "inside every run: all arms, their groups, all times, the recording"


@pytest.fixture(scope="module")
def study(tmp_path_factory):
    """One scenario with 3 seeds instead of seven with 40 and more; no second detector (it needs a graphics card)."""
    with pytest.MonkeyPatch.context() as m:
        m.setattr(programme, "STUDY", ("SC2",))
        m.setattr(programme, "OWN", ("latency-0", "forest"))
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
        write_json(store.root / "early-check.json", note | {"owner_decision": "a test"})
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
    e = out["scenarios"]["SC2"]
    assert e["tests"]["n"] == 3 and e["failed_seeds"] == [] and set(e["factors"]) >= {"latency-0", "corrected", "accept-all", "lambda-0.9"}
    share = {k.split("/")[-1]: v["mean"] for k, v in e["arms"]["M-drift"]["numbers"].items() if k.startswith("staleness/occupancy_share/post/")}
    assert sum(share.values()) == pytest.approx(1)
    text = (copy.root / "claims.md").read_text("utf-8")
    assert text.index("## SC2") < text.index("## Synthesis") < text.index("## Early check")  # scenarios first (8.4)
    for words in ("Rehearsal on made-up streams", "Cost of rule authority after the change", "Gain of maintenance over frozen rules, MCC", "Gain of maintenance over frozen rules, class-balanced", "Rule-by-rule maintenance against rebuilding", "Withdrawal as the only group", "Division of the gain over frozen rules",
                  "adaptive random forest", "Corrected data, H1", "H1 has no synthesis", "no verdict"):  # fmt: skip
        assert words in text, words
    assert "nan" not in text.lower().replace("maintenan", "")


def test_the_program_that_reads_must_be_the_one_that_ran(copy, monkeypatch):
    assert faults(copy) == {}
    monkeypatch.setattr(programme, "code_hash", lambda: "changed after the runs")
    with pytest.raises(Sealed, match="not the one that was verified"):
        programme.analyse_all(copy)
    assert "this program is not the one that made the runs" in faults(copy)[SOUND]


def test_nothing_may_change_after_the_verification(copy):
    assert faults(copy) == {}
    path, status = copy.status_path(SC, "primary", 2001), copy.status(SC, "primary", 2001)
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
    write_json(copy.root / "early-check.json", {k: v for k, v in early.items() if k != "owner_decision"})
    assert faults(copy) == {"the early check came first": ["no verdict, and no decision of the owner on record"]}
    write_json(copy.root / "early-check.json", early)
    write_json(copy.root / "seed-numbers.json", {SC: numbers[SC] | {"underpowered": not numbers[SC]["underpowered"]}})
    assert faults(copy) == {"the numbers of seeds follow the rule": [SC]}
    write_json(copy.root / "seed-numbers.json", numbers | {"SYN-SC3-small": numbers[SC] | {"n_max": 120}})
    assert "one upper limit for the numbers of seeds" in faults(copy)
    with pytest.raises(SystemExit, match="another upper limit"):
        programme.seed_numbers(copy, 3)


def test_a_seed_that_is_a_copy_of_another_is_found(copy):
    old, new = (copy.sealed_path(SC, "primary", s) for s in (2000, 2001))
    shutil.rmtree(new), shutil.copytree(old, new)
    write_json(copy.status_path(SC, "primary", 2001), copy.status(SC, "primary", 2000) | {"seed": 2001})
    assert faults(copy)[SOUND] == [f"{SC} primary 2001: the same recording as seed 2000"]


def test_a_failed_run_that_was_replaced_is_found(copy):
    path = copy.status_path(SC, "primary", 2002)
    write_json(path.with_name("attempt-1-2002.json"), copy.status(SC, "primary", 2002) | {"state": "interrupted"})
    assert faults(copy) == {}  # an interrupted run may start again
    write_json(path.with_name("attempt-1-2002.json"), copy.status(SC, "primary", 2002) | {"state": "failed", "files": {}})
    assert faults(copy) == {"nothing but interrupted runs was set aside": [f"{SC} primary 2002: failed"]}


def test_missing_and_altered_files_are_found_and_nothing_is_opened(copy):
    """The altered file belongs to the first seeds, from which the seed rule has to be computed again."""
    write_json(copy.root / "verification.json", {"passed": True, "files": {}})  # an old record must not survive
    write_sealed(copy.sealed_path(SC, "primary", 2000) / "outcomes.json.gz", {"core": {}})
    found = faults(copy)
    assert found[SOUND] == [f"{SC} primary 2000: files missing or changed"] and "not checked" in found["the numbers of seeds follow the rule"][0]
    write_json(copy.status_path(SC, "primary", 2000), copy.status(SC, "primary", 2000) | {"files": {}})  # a record without fingerprints
    assert faults(copy)[SOUND] == [f"{SC} primary 2000: files missing or changed"]


def test_faults_inside_the_arms_are_found(copy):
    drift = copy.sealed_path(SC, "primary", 2000) / "arms.json.gz"
    with gzip.open(drift) as f:
        assert json.load(f)["core"]["M-drift"]["transactions"]  # else the changes below would test nothing

    def one_after_another(change, words):
        kept = drift.read_bytes(), copy.status(SC, "primary", 2000)
        reseal(copy, 2000, "arms", change)
        got = faults(copy)
        assert set(got) == {INSIDE} and any(words in x for x in got[INSIDE]), got
        drift.write_bytes(kept[0]), write_json(copy.status_path(SC, "primary", 2000), kept[1])

    one_after_another(lambda v: v["core"]["K-wd"]["transactions"][0]["effects"].append(["new_addition", "add", "x", None]), "a group that is switched off")
    one_after_another(lambda v: v["core"]["K-wd"].update(transactions=[], versions=v["core"]["K-wd"]["versions"][:1]), "K-wd: not the opportunities of M-drift")
    one_after_another(lambda v: v["core"]["F"]["versions"][0].update(start=700), "F: versions out of order")
    one_after_another(lambda v: v["core"]["F"].update(transactions=v["core"]["M-per"]["transactions"]), "F: maintained, although it never is")
    assert faults(copy) == {}
