"""Runs, records, sealing, and the programs that may read sealed results (protocol 8.5, 8.6, 9, 10)."""
import gzip
import json

import numpy as np
import pytest

from rulelayer import blinded, programme, run
from rulelayer.outcomes import DETECTION, EXPLANATION
from rulelayer.settings import CONFIRMATORY_ARMS, CORE_ARMS
from rulelayer.store import Results, Sealed, code_hash, run_hash, write_json, write_sealed

SCENARIO, SEED = "SYN-SC1-small", 1000
GO = {"verdict": "go", "given": "2000-01-01T00:00:00+00:00", "sealed_sha256": "", "code_sha256": "", "run_sha256": run_hash()}


def fresh(path, name="synthetic-test"):
    store = Results(path / name)
    write_json(store.root / "early-check.json", GO)
    return store


@pytest.fixture(scope="module")
def real(tmp_path_factory):
    """One small run of everything that shares a recording, made twice from nothing."""
    out = []
    for k in range(2):
        store = fresh(tmp_path_factory.mktemp(f"real{k}"))
        run.many("primary", SCENARIO, [SEED], store.root)
        out.append((store, store.status(SCENARIO, "primary", SEED)))
    return out


def opened(store, status, name="outcomes"):
    with gzip.open(store.sealed_path(status["scenario"], status["job"], status["seed"]) / f"{name}.json.gz") as f:
        return json.load(f)


def without_times(x):
    if isinstance(x, dict):
        return {k: without_times(v) for k, v in x.items() if k not in ("seconds", "cost")}
    return [without_times(v) for v in x] if isinstance(x, list) else x


# ---------------------------------------------------------------- a real run
pytestmark = pytest.mark.xdist_group("runs")


def test_a_run_holds_every_arm_and_module(real):
    store, status = real[0]
    assert status["state"] == "done" and status["arms_failed"] == {} and status["phase_a_sha256"] == status["phase_a_sha256_after"]
    got = opened(store, status)
    assert set(got["core"]) == set(CORE_ARMS) and len(got["core"]) == 21
    assert set(got["provenance-P2"]) == set(got["provenance-P1o"]) == set(got["lambda-0.9"]) == {"F", "M-drift", "M-per"}
    assert set(got["accept-all"]) == set(got["horizon-5000"]) == set(got["horizon-15000"]) == {"M-drift", "M-per"}
    assert got["core"]["M-drift"] != got["accept-all"]["M-drift"]
    assert programme._inside(store, status) == []


def test_the_same_seed_gives_the_same_run(real):
    (a, first), (b, second) = real
    assert first["phase_a_sha256"] == second["phase_a_sha256"] and first["stream_sha256"] == second["stream_sha256"]
    assert first["files"]["arms.json.gz"] == second["files"]["arms.json.gz"]
    assert without_times(opened(a, first)) == without_times(opened(b, second))


def test_the_open_record_holds_no_result(real):
    _, status = real[0]
    assert set(status) == {"scenario", "job", "seed", "code_sha256", "run_sha256", "versions", "state", "error", "files", "stream_sha256", "boundary", "device",
                           "phase_a_sha256", "phase_a_sha256_after", "arms_failed", "finished"}  # fmt: skip


def test_a_finished_run_is_not_repeated(real, monkeypatch, capsys):
    store, _ = real[0]
    monkeypatch.setattr(run, "compute", lambda *a: pytest.fail("ran again"))
    run.many("primary", SCENARIO, [SEED], store.root)
    assert "0 to run" in capsys.readouterr().out


def test_faults_inside_a_run_are_noticed(real, tmp_path):
    """Move one version forward in time, drop one arm, exchange the recording."""
    store, status = real[0]
    copy = Results(tmp_path / "synthetic-copy")
    folder, to = store.sealed_path(SCENARIO, "primary", SEED), copy.sealed_path(SCENARIO, "primary", SEED)
    to.mkdir(parents=True)
    for f in status["files"]:
        (to / f).write_bytes((folder / f).read_bytes())
    arms = opened(store, status, "arms")
    arm = next(a for a, r in arms["core"].items() if len(r["versions"]) > 1)
    arms["core"][arm]["versions"][1]["start"] -= 1
    write_sealed(to / "arms.json.gz", arms)
    assert programme._inside(copy, status) == [f"core/{arm}: a version acts before its evidence was complete"]
    write_sealed(to / "arms.json.gz", opened(store, status, "arms"))
    got = opened(store, status)
    del got["core"]["K-wd"]
    write_sealed(to / "outcomes.json.gz", got)
    assert programme._inside(copy, status) == ["core: no outcome of K-wd"]
    assert programme._inside(copy, status | {"arms_failed": {"core/K-wd": "x"}}) == []
    write_sealed(to / "outcomes.json.gz", opened(store, status))
    assert programme._inside(copy, status | {"phase_a_sha256": "x"}) == ["the stored recording is not the one that the arms read"]
    assert not copy.intact(status | {"files": {"arms.json.gz": "x"}})


# ---------------------------------------------------------------- failures and interruptions
def fake(content):
    return lambda job, scenario, seed: ({"outcomes": content, "arrays": {"x": np.zeros(3)}}, {"arms_failed": {}, "stream_sha256": "s"})


def test_a_failure_is_kept_and_not_repeated(tmp_path, monkeypatch, capsys):
    store = fresh(tmp_path)

    def broken(job, scenario, seed):
        raise ValueError("a fault")

    monkeypatch.setattr(run, "compute", broken)
    assert run.many("latency-0", SCENARIO, [1000, 1001], store.root)["failed"] == 2
    monkeypatch.setattr(run, "compute", lambda *a: pytest.fail("ran again"))
    run.many("latency-0", SCENARIO, [1000, 1001], store.root)
    s = store.status(SCENARIO, "latency-0", 1000)
    assert s["state"] == "failed" and "a fault" in s["error"] and "kept as failed" in capsys.readouterr().out


@pytest.mark.parametrize("error", [
    MemoryError("x"), OSError(28, "No space left"), RuntimeError("CUDA out of memory"), RuntimeError("bad allocation"), RuntimeError("CUDA error: unknown error"),
    RuntimeError("cuDNN error: CUDNN_STATUS_INTERNAL_ERROR"), ImportError("DLL load failed while importing _ufuncs: The paging file is too small for this operation to complete."),
])  # fmt: skip
def test_an_interruption_from_outside_runs_again(tmp_path, monkeypatch, error):
    store = fresh(tmp_path)

    def stopped(job, scenario, seed):
        raise error

    monkeypatch.setattr(run, "compute", stopped)
    assert run.many("latency-0", SCENARIO, [1000], store.root)["interrupted"] == 1
    monkeypatch.setattr(run, "compute", fake({"core": {}}))
    assert run.many("latency-0", SCENARIO, [1000], store.root)["done"] == 1
    kept = store.status_path(SCENARIO, "latency-0", 1000).with_name("attempt-1-1000.json")
    assert json.loads(kept.read_text())["state"] == "interrupted" and len(store.runs()) == 1


def test_an_assertion_on_the_graphics_card_is_an_error_of_the_code():
    """The full texts of PyTorch 2.11. Every one ends with the same hint on assertions."""
    hint = ("\nCUDA kernel errors might be asynchronously reported at some other API call, so the stacktrace below might be incorrect."
            "\nFor debugging consider passing CUDA_LAUNCH_BLOCKING=1\nCompile with `TORCH_USE_CUDA_DSA` to enable device-side assertions.\n")  # fmt: skip
    assert not run.from_outside(RuntimeError("CUDA error: device-side assert triggered" + hint)) and not run.from_outside(ValueError("cuda"))
    assert run.from_outside(RuntimeError("CUDA error: unknown error" + hint)) and run.from_outside(RuntimeError("CUDA error: invalid device ordinal" + hint))


def test_the_second_detector_has_a_process_for_every_run(tmp_path, monkeypatch):
    """A card that stopped answering stays lost to the process that used it, and to no other."""
    made = []

    class Pool:
        def __init__(self, workers, **more):
            made.append((workers, more))

        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def submit(self, f, *a):
            from concurrent.futures import Future

            out = Future()
            out.set_result(f(*a))
            return out

    store = fresh(tmp_path)
    monkeypatch.setattr(run, "ProcessPoolExecutor", Pool), monkeypatch.setattr(run, "compute", fake({"core": {}}))
    assert run.many("detector-B2", SCENARIO, [1000, 1001], store.root)["done"] == 2 and made == [(1, {"max_tasks_per_child": 1})]
    run.many("latency-0", SCENARIO, [1000, 1001], store.root, 2)
    assert made[1:] == [(2, {})]


def test_a_program_that_changes_under_a_run_leaves_no_result(tmp_path, monkeypatch):
    store = fresh(tmp_path)
    monkeypatch.setattr(run, "compute", fake({"core": {}})), monkeypatch.setattr(run, "unchanged", lambda: False)
    assert run.many("latency-0", SCENARIO, [1000], store.root)["interrupted"] == 1
    assert "was changed while the run was under way" in store.status(SCENARIO, "latency-0", 1000)["error"] and not store.sealed_path(SCENARIO, "latency-0", 1000).exists()
    # a worker that starts after the frozen program was changed does not begin a real run
    study = fresh(tmp_path, "study")
    monkeypatch.setattr(run, "frozen_code", lambda: "the frozen one")
    with pytest.raises(SystemExit, match="changed after the freeze"):
        run.one("primary", "SC1", 1000, study.root)
    assert study.runs() == []


def test_changed_data_are_noticed_before_anything_is_computed(monkeypatch):
    """The boundary and the labels of the evaluator are in a file of their own, which the hash of the stream does not cover."""
    from rulelayer import scenarios

    want = scenarios.recorded("SC5")
    facts = {"stream_sha256": want["stream_sha256"], "boundary": 90000}
    assert want["boundary"] == 90000 and run.same_data("SC5", "", facts, True) is None
    for changed, labels in (({"boundary": 90001}, True), ({"stream_sha256": "x"}, True), ({}, False)):
        with pytest.raises(OSError, match="not those of the manifest"):
            run.same_data("SC5", "", facts | changed, labels)
    with pytest.raises(OSError):
        run.same_data(SCENARIO, "", facts, False)


def test_the_list_of_streams_belongs_to_the_frozen_program(tmp_path, monkeypatch):
    from rulelayer import store

    here = tmp_path / "rulelayer"
    here.mkdir()
    for name, text in (("run.py", "a"), ("claims.py", "b"), ("manifest.json", "{}")):
        (here / name).write_text(text)
    (tmp_path / "requirements.txt").write_text("c")
    monkeypatch.setattr(store, "__file__", str(here / "store.py"))
    whole, runs = store.code_hash(), store.run_hash()
    (here / "claims.py").write_text("corrected")
    assert store.code_hash() != whole and store.run_hash() == runs and not store.unchanged()
    (here / "manifest.json").write_text("{ }")
    assert store.run_hash() != runs


def test_a_killed_worker_does_not_stop_the_programme(tmp_path, monkeypatch, capsys):
    """The computer kills the process of seed 1002: its run and those not begun go on, with one worker fewer."""
    from concurrent.futures import Future
    from concurrent.futures.process import BrokenProcessPool

    store, pools, begun = fresh(tmp_path), [], []

    def compute(job, scenario, seed):
        begun.append(seed)
        if begun.count(1002) == 1 and seed == 1002:
            raise KeyboardInterrupt  # nothing in the run can catch the end of its process
        return fake({"core": {}})(job, scenario, seed)

    class Pool:
        def __init__(self, workers):
            pools.append(workers)
            self.broken = False

        __enter__ = lambda self: self
        __exit__ = lambda self, *a: None

        def submit(self, do, *a):
            f = Future()
            try:
                if self.broken:
                    raise KeyboardInterrupt
                f.set_result(do(*a))
            except KeyboardInterrupt:
                self.broken = True
                f.set_exception(BrokenProcessPool("killed"))
            return f

    monkeypatch.setattr(run, "compute", compute)
    monkeypatch.setattr(run, "ProcessPoolExecutor", Pool)
    count = run.many("latency-0", SCENARIO, range(1000, 1006), store.root, workers=3)
    assert count == {"done": 6, "failed": 0, "interrupted": 0} and pools == [3, 2]
    assert sorted(begun) == [1000, 1001, 1002, 1002, 1003, 1004, 1005]  # a finished run is not repeated
    left = store.status_path(SCENARIO, "latency-0", 1002).with_name("attempt-1-1002.json")
    assert "cut off without an end" in json.loads(left.read_text())["error"] and "go on with 2" in capsys.readouterr().out


def test_a_run_cut_off_by_a_power_failure_leaves_a_trace(tmp_path, monkeypatch):
    store = fresh(tmp_path)

    def off(*a):
        raise KeyboardInterrupt

    monkeypatch.setattr(run, "compute", off)
    with pytest.raises(KeyboardInterrupt):
        run.many("latency-0", SCENARIO, [1000], store.root)
    s = store.status(SCENARIO, "latency-0", 1000)
    assert s["state"] == "interrupted" and s["finished"] is None and "interrupted, has to run again" in programme._sound(store, [s])[0]


def test_one_failed_arm_does_not_stop_the_others(tmp_path, monkeypatch):
    from rulelayer.arms import Replay

    store, whole = fresh(tmp_path), Replay.run

    def some(self, arm):
        if arm == "M-per":
            raise ValueError("this arm fails")
        return whole(self, arm)

    monkeypatch.setattr(Replay, "run", some)
    run.many("latency-0", SCENARIO, [1000], store.root)
    s = store.status(SCENARIO, "latency-0", 1000)
    assert s["state"] == "done" and list(s["arms_failed"]) == ["core/M-per"] and set(opened(store, s)["core"]) == {"N", "F", "M-drift"}
    assert programme._usable([s]) == [] and programme._usable([s | {"arms_failed": {"core/M-lag": "x"}}]) != []


def test_results_of_other_code_are_not_mixed_in(tmp_path, monkeypatch):
    store = fresh(tmp_path)
    monkeypatch.setattr(run, "compute", fake({"core": {}}))
    run.many("latency-0", SCENARIO, [1000], store.root)
    monkeypatch.setattr(run, "run_hash", lambda: "other")
    with pytest.raises(SystemExit, match="another version of the part that makes the runs"):
        run.many("latency-0", SCENARIO, [1000, 1001], store.root)
    write_json(store.root / "early-check.json", GO | {"run_sha256": "other"})  # and even if the check were of the new version
    with pytest.raises(SystemExit, match="other code"):
        run.many("latency-0", SCENARIO, [1000, 1001], store.root)


# ---------------------------------------------------------------- what may run, and when
def test_what_is_refused(tmp_path, monkeypatch):
    store = fresh(tmp_path)
    no = lambda job, scenario, seeds, s=store: pytest.raises(SystemExit, run.permitted, job, scenario, seeds, s)
    no("primary", "SC1", [1000])  # a real scenario in a synthetic programme
    no("primary", SCENARIO, [999]), no("primary", SCENARIO, [1040]), no("latency-0", SCENARIO, [1010])
    no("check", SCENARIO, [1000]), no("primary", "SYN-EC1-small", [8000]), no("corrected", "SYN-SC5-small", [5000])
    no("check", "SYN-EC1-small", [8000])  # the verdict has been given
    # versions and further streams: only where the design has them, and no more seeds than it says
    run.permitted("corrected", SCENARIO, [1039], store), no("corrected", SCENARIO, [1040])
    run.permitted("new-botnet", "SYN-SC7-small", [7009], store), no("new-botnet", "SYN-SC7-small", [7010]), no("new-botnet", "SYN-SC4-small", [4000])
    run.permitted("further", "SYN-SC6-wed14-small", [6210, 6214], store), no("further", "SYN-SC6-wed14-small", [6215]), no("further", "SYN-SC6-small", [6000])
    no("primary", "SYN-SC6-wed14-small", [6210])
    run.permitted("primary", SCENARIO, [1000, 1039], store)
    write_json(store.root / "seed-numbers.json", {SCENARIO: {"n_final": 60, "underpowered": False}})
    run.permitted("primary", SCENARIO, [1059], store), no("primary", SCENARIO, [1060])
    empty = Results(tmp_path / "synthetic-empty")
    no("primary", SCENARIO, [1000], empty), run.permitted("check", "SYN-EC1-small", [8000], empty)  # the check comes first
    stop = fresh(tmp_path, "synthetic-stop")
    write_json(stop.root / "early-check.json", GO | {"verdict": "no-go"})
    no("primary", SCENARIO, [1000], stop)
    said = {"on_verdicts": ["no-go"], "scenarios_amended": False, "text": "as it is", "run_sha256": run_hash()}
    write_json(stop.root / "early-check.json", GO | {"verdict": "no-go", "owner_decisions": [said | {"on_verdicts": ["no verdict"]}]})
    no("primary", SCENARIO, [1000], stop)  # a decision on another verdict
    write_json(stop.root / "early-check.json", GO | {"verdict": "no-go", "owner_decisions": [said]})
    run.permitted("primary", SCENARIO, [1000], stop)
    study = fresh(tmp_path, "study")
    monkeypatch.setattr(run, "frozen_code", lambda: None)
    no("primary", "SC1", [1000], study)
    monkeypatch.setattr(run, "frozen_code", lambda: code_hash())
    run.permitted("primary", "SC1", [1000], study), no("primary", SCENARIO, [1000], study)


def test_a_check_by_another_version_of_the_runs_holds_for_nothing(tmp_path):
    """After a repair of the part that makes the runs, the check is repeated too (9): said before the first run,
    not after the last. An amendment after a no-go is no repair, but a repair after the amendment is one."""
    store = fresh(tmp_path)
    said = {"on_verdicts": ["no-go"], "text": "x", "scenarios_amended": True, "run_sha256": run_hash()}
    other = GO | {"run_sha256": "before"}
    for note in (other, other | {"verdict": "no-go", "owner_decisions": [said | {"scenarios_amended": False}]},
                 other | {"verdict": "no-go", "owner_decisions": [said | {"run_sha256": "the amended program, repaired since"}]},
                 other | {"owner_decisions": [said]}):  # fmt: skip
        write_json(store.root / "early-check.json", note)
        with pytest.raises(SystemExit, match="another version of the part that makes the runs"):
            run.permitted("primary", SCENARIO, [1000], store)
    for more in ([], [said | {"scenarios_amended": False, "text": "a remark later on"}]):  # it takes nothing back
        write_json(store.root / "early-check.json", other | {"verdict": "no-go", "owner_decisions": [said, *more]})
        run.permitted("primary", SCENARIO, [1000], store)


def test_the_same_program_gets_no_second_check_in_another_folder(tmp_path):
    fresh(tmp_path, "synthetic-a-before-1")
    new = Results(tmp_path / "synthetic-a")
    with pytest.raises(SystemExit, match="in synthetic-a-before-1"):
        run.permitted("check", "SYN-EC1-small", [8000], new)
    write_json(tmp_path / "synthetic-a-before-1" / "early-check.json", GO | {"run_sha256": "before the repair"})
    run.permitted("check", "SYN-EC1-small", [8000], new)
    assert [n["folder"] for n in new.earlier()] == ["synthetic-a-before-1"]
    write_json(new.root / "early-check.json", GO | {"run_sha256": "before the repair"})  # then the other folder is a copy
    assert new.earlier() == []
    write_json(new.root / "early-check.json", GO | {"given": "1999-01-01T00:00:00+00:00"})  # or a later set
    assert new.earlier() == []


def test_no_name_of_a_folder_gives_the_study_a_second_check(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "frozen_code", lambda: code_hash())
    fresh(tmp_path, "old-study"), fresh(tmp_path, "synthetic-full")
    for name in ("study", "study2", "second"):
        assert [n["folder"] for n in Results(tmp_path / name).earlier()] == ["old-study"]  # a rehearsal is no set of runs
        with pytest.raises(SystemExit, match="in old-study"):
            run.permitted("check", "EC1", [8000], Results(tmp_path / name))


def test_a_damaged_record_counts_as_an_interruption(tmp_path, monkeypatch):
    store = fresh(tmp_path)
    monkeypatch.setattr(run, "compute", fake({"core": {}}))
    run.many("latency-0", SCENARIO, [1000, 1001], store.root)
    path = store.status_path(SCENARIO, "latency-0", 1000)
    path.write_bytes(bytes(500))
    assert store.status(SCENARIO, "latency-0", 1000)["state"] == "interrupted" and len(store.runs()) == 2
    assert run.many("latency-0", SCENARIO, [1000, 1001], store.root)["done"] == 1
    assert [(s["seed"], s["state"], s["job"]) for s in store.attempts()] == [(1000, "interrupted", "latency-0")]
    (store.root / "seed-numbers.json").write_bytes(bytes(9))
    with pytest.raises(SystemExit, match="seed-numbers.json is damaged. Put back a copy"):
        store.note("seed-numbers")


def test_a_file_that_is_open_elsewhere_stops_nothing(tmp_path, monkeypatch):
    import os

    from rulelayer import store as st

    real, calls = os.replace, []

    def busy(old, new):
        calls.append(new)
        if len(calls) < 4:
            raise PermissionError(5, "Access is denied")
        real(old, new)

    monkeypatch.setattr(st.os, "replace", busy), monkeypatch.setattr(st.time, "sleep", lambda s: None)
    write_json(tmp_path / "x.json", {"a": 1})
    assert json.loads((tmp_path / "x.json").read_text()) == {"a": 1} and len(calls) == 4
    monkeypatch.setattr(st.os, "replace", lambda *a: calls.clear() or busy(*a))
    with pytest.raises(PermissionError):
        write_json(tmp_path / "x.json", {"a": 2})


def test_no_worker_writes_into_a_folder_without_a_verdict(tmp_path):
    with pytest.raises(SystemExit, match="without the verdict"):
        run.one("latency-0", SCENARIO, 1000, tmp_path / "synthetic-new")


def test_a_finished_run_with_a_damaged_file_runs_again(tmp_path, monkeypatch, capsys):
    store = fresh(tmp_path)
    monkeypatch.setattr(run, "compute", fake({"core": {}}))
    run.many("latency-0", SCENARIO, [1000, 1001], store.root)
    path = store.sealed_path(SCENARIO, "latency-0", 1000) / "outcomes.json.gz"
    path.write_bytes(bytes(len(path.read_bytes())))  # what a power failure can leave
    assert run.many("latency-0", SCENARIO, [1000, 1001], store.root)["done"] == 1 and "has to give the same recording" in capsys.readouterr().out
    old = store.attempts()
    assert [(s["seed"], s["state"]) for s in old] == [(1000, "done")] and store.intact(store.status(SCENARIO, "latency-0", 1000))


def test_the_second_detector_never_runs_on_the_processor(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(run, "frozen_code", lambda: code_hash())
    study = fresh(tmp_path, "study")
    monkeypatch.setattr(run, "has_card", lambda: False)
    monkeypatch.setattr(run, "one", lambda *a: pytest.fail("no run without the card"))
    assert run.many("detector-B2", "SC1", [1000], study.root) == {"done": 0, "failed": 0, "interrupted": 0}  # the others can go on
    assert "left out" in capsys.readouterr().out and study.runs() == []
    # the card is lost between two runs, or in the middle of one
    stream, truth = run.load(SCENARIO)
    monkeypatch.setattr(run, "load", lambda *a: (stream, truth)), monkeypatch.setattr(run, "same_data", lambda *a: None)
    with pytest.raises(OSError, match="needs the graphics card"):
        run.compute("detector-B2", "SC1", 1000)
    run.right_processor("detector-B2", "SC1", ["cuda", "cuda"]), run.right_processor("primary", "SC1", ["cpu"]), run.right_processor("detector-B2", SCENARIO, ["cpu"])
    for job, scenario, used in (("detector-B2", "SC1", ["cuda", "cpu"]), ("detector-B2", "SC1", ["cpu"]), ("primary", "SC1", ["cuda"]), ("detector-B2", SCENARIO, ["cuda", "cpu"])):
        with pytest.raises(OSError):
            run.right_processor(job, scenario, used)


def test_a_damaged_stream_file_is_no_failure_of_the_run(monkeypatch):
    """The stream files are archives with check sums: a flipped bit ends in an error of the archive."""
    from zipfile import BadZipFile

    from rulelayer import scenarios

    for error in (BadZipFile("Bad CRC-32"), ValueError("cannot load"), EOFError("no data left"), KeyError("x")):
        def damaged(*a, e=error):
            raise e

        monkeypatch.setattr(scenarios, "load", damaged)
        with pytest.raises(OSError, match="cannot be read") as e:
            run.compute("primary", "SC1", 1000)
        assert run.from_outside(e.value)


def test_other_versions_and_further_streams_run_all_confirmatory_arms(tmp_path):
    """Another new attack leaves everything before the change as it was; a further stream does not."""
    from rulelayer.settings import CONFIRMATORY_ARMS
    from rulelayer.store import read_arrays

    store, before = fresh(tmp_path), {}
    for job, scenario, seed in (("latency-0", "SYN-SC7-small", 7000), ("new-hoic", "SYN-SC7-small", 7000), ("further", "SYN-SC7-wed14-small", 7210)):
        run.many(job, scenario, [seed], store.root)
        s = store.status(scenario, job, seed)
        assert s["state"] == "done" and s["arms_failed"] == {} and programme._inside(store, s) == []
        assert set(opened(store, s)["core"]) == set(run.arms_of(job))
    assert run.arms_of("new-hoic") == run.arms_of("further") == run.arms_of("corrected") == CONFIRMATORY_ARMS and len(CONFIRMATORY_ARMS) == 18
    plain, version = run.load("SYN-SC7-small"), run.load("SYN-SC7-small", "new-hoic")
    assert np.array_equal(plain[0].x[:4000], version[0].x[:4000]) and not np.array_equal(plain[0].x[4000:], version[0].x[4000:])
    assert plain[0].scenario == version[0].scenario  # hence the same random numbers, seed by seed


# ---------------------------------------------------------------- made-up results for the reading programs
def outcome(post, coverage=0.8, pre=0.9):
    cell = lambda v: {m: v for m in DETECTION + EXPLANATION} | {"coverage": coverage}
    return {
        "regions": {"pre": cell(pre), "post": cell(post)}, "churn": {"mean": 0.1}, "compatibility": {"mean": 0.9}, "empty_layer": {"post": 0.0},
        "lifecycle": {"completed": 3, "opened_in_post_and_completed": 2},
    }  # fmt: skip


def put(store, scenario, job, seed, core, **more):
    folder = store.sealed_path(scenario, job, seed)
    write_sealed(folder / "outcomes.json.gz", {"core": core})
    for name in ("arms.json.gz", "log.json.gz", "recording.npz"):
        write_sealed(folder / name, name)
    from rulelayer.store import sha256_file

    write_json(store.status_path(scenario, job, seed), {
        "scenario": scenario, "job": job, "seed": seed, "state": "done", "error": None, "arms_failed": {}, "code_sha256": code_hash(), "run_sha256": run_hash(),
        "files": {p.name: sha256_file(p) for p in folder.iterdir()}, "phase_a_sha256": f"a{seed}", "phase_a_sha256_after": f"a{seed}",
        "stream_sha256": "s", "boundary": 1, "device": "cpu", "versions": {}, "finished": "2026-01-01T00:00:00+00:00"} | more)  # fmt: skip


def checked(path, effect, sd=0.02, **more):
    store = Results(path / "synthetic-check")
    rng = np.random.default_rng(0)
    for scenario, first in (("SYN-EC1", 8000), ("SYN-EC2", 9000)):
        for seed in range(first, first + 40):
            put(store, scenario, "check", seed, {"N": outcome(0.9 + effect + rng.normal(0, sd)), "F": outcome(0.9)}, **more)
    return store


def test_early_check(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(programme, "ROOT", tmp_path)
    store = checked(tmp_path / "outputs", 0.0)
    programme.main(["check", "--programme", "synthetic-check"])
    assert capsys.readouterr().out == "early check: no-go\n"  # one word, nothing else
    assert set(store.note("early-check")) == {"verdict", "sealed_sha256", "code_sha256", "run_sha256", "given", "runs"}
    with pytest.raises(SystemExit, match="not repeated"):
        programme.early_check(store)
    assert abs(programme.early_values(store)["EC1"]["H1"]["mean"]) < 0.02
    go = checked(tmp_path / "b", 0.1)
    assert programme.early_check(go)["verdict"] == "go"
    with pytest.raises(Sealed):
        programme.early_values(go)


def test_no_verdict_from_incomplete_or_unsound_runs(tmp_path):
    store = checked(tmp_path / "a", 0.0)
    store.status_path("SYN-EC1", "check", 8000).unlink()
    with pytest.raises(SystemExit, match="1 of 40 runs are missing"):
        programme.early_check(store)
    touched = checked(tmp_path / "b", 0.0, phase_a_sha256_after="b")
    with pytest.raises(SystemExit, match="changed by an arm"):
        programme.early_check(touched)
    altered = checked(tmp_path / "c", 0.0)
    write_sealed(altered.sealed_path("SYN-EC1", "check", 8000) / "outcomes.json.gz", {"core": {}})
    with pytest.raises(SystemExit, match="missing or changed"):
        programme.early_check(altered)
    few = checked(tmp_path / "d", 0.0)
    for seed in range(8000, 8005):
        write_json(few.status_path("SYN-EC1", "check", seed), few.status("SYN-EC1", "check", seed) | {"state": "failed", "files": {}})
    assert programme.early_check(few)["verdict"] == "no verdict"


def test_seed_numbers(tmp_path, capsys, monkeypatch):
    monkeypatch.setattr(programme, "ROOT", tmp_path)
    store = Results(tmp_path / "outputs" / "synthetic-seeds")
    rng, drawn = np.random.default_rng(1), {}
    for scenario, first, sd in (("SYN-SC1", 1000, 0.03), ("SYN-SC2", 2000, 0.07), ("SYN-SC3", 3000, 0.3)):
        for seed in range(first, first + 40):
            d = rng.normal(0, sd)
            drawn.setdefault(scenario, []).append(d)
            put(store, scenario, "primary", seed, {a: outcome(0.9) for a in CONFIRMATORY_ARMS} | {"M-drift": outcome(0.9 + d)})
    store.status_path("SYN-SC3", "primary", 3039).unlink()  # its first 40 seeds have not ended
    programme.main(["seeds", "--programme", "synthetic-seeds"])
    said = capsys.readouterr().out.splitlines()
    note = store.note("seed-numbers")
    assert said[0] == "SYN-SC1: 40 seeds" and len(said) == 2 and "SYN-SC3" not in note
    assert set(note["SYN-SC2"]) == {"n_final", "underpowered", "n_max", "given", "code_sha256"} and note["SYN-SC2"]["n_final"] > 40
    for scenario in note:
        assert note[scenario] == note[scenario] | blinded.seeds_needed(drawn[scenario])
    put(store, "SYN-SC1", "primary", 1000, {a: outcome(0.1) for a in CONFIRMATORY_ARMS} | {"M-drift": outcome(0.9)})
    assert programme.seed_numbers(store) == note  # a number that was given is not computed again


def test_results_stay_sealed_until_verified(tmp_path, monkeypatch):
    store = fresh(tmp_path)
    put(store, "SYN-SC1", "primary", 1000, {"N": outcome(0.9)})
    s = store.status("SYN-SC1", "primary", 1000)
    for reason in ("analysis", "early check, after a no-go", "curiosity"):
        with pytest.raises(Sealed):
            store.outcomes(s, reason)
    with pytest.raises(Sealed):
        programme.analyse_all(store) if store.note("seed-numbers") else store.outcomes(s, "analysis")
    write_json(store.root / "verification.json", {"passed": False, "files": {"SYN-SC1/primary/1000": s["files"]}})
    with pytest.raises(Sealed):
        store.outcomes(s, "analysis")
    write_json(store.root / "verification.json", {"passed": True, "files": {"SYN-SC1/primary/1000": s["files"]}})
    assert store.outcomes(s, "analysis")["core"]["N"]["regions"]["post"]["mcc"] == 0.9
    put(store, "SYN-SC1", "primary", 1000, {"N": outcome(0.8)})  # exchanged after the verification
    with pytest.raises(Sealed, match="not the run that was verified"):
        store.outcomes(store.status("SYN-SC1", "primary", 1000), "analysis")
