"""Outcomes against hand-worked cases and a second, plain computation (protocol 7)."""
from collections import Counter
from types import SimpleNamespace

import numpy as np
import pytest
from conftest import SMALL
from sklearn import metrics

from rulelayer import outcomes
from rulelayer.arms import fuse
from rulelayer.detector import probability
from rulelayer.lifecycle import ACTIVE
from rulelayer.outcomes import evaluate, mcc_at, rule_state, scores, weighted, windows_of
from rulelayer.rules import lower, upper
from rulelayer.settings import CORE_ARMS, PRIMARY


def test_windows_never_cross_the_boundary():
    w = windows_of(12_000, 30_500, 5_000)
    assert w[:3] == [(0, 5_000, "pre"), (5_000, 10_000, "pre"), (10_000, 12_000, "pre")]
    assert w[3] == (12_000, 17_000, "post") and w[-1] == (27_000, 30_500, "post")
    assert len(windows_of(40_000, 120_000, 5_000)) == 24 and len(windows_of(90_000, 443_500, 5_000)) == 18 + 71


def test_scores_against_the_library():
    rng = np.random.default_rng(0)
    y, s = (rng.random(500) < 0.2).astype(int), rng.random(500)
    s[y == 1] += 0.4
    p = (s >= 0.8).astype(int)
    got = scores(y, p, s)
    assert got["mcc"] == pytest.approx(metrics.matthews_corrcoef(y, p)) and got["f1"] == pytest.approx(metrics.f1_score(y, p))
    assert got["precision"] == pytest.approx(metrics.precision_score(y, p)) and got["recall"] == pytest.approx(metrics.recall_score(y, p))
    assert got["fpr"] == pytest.approx(p[y == 0].mean()) and got["ap"] == pytest.approx(metrics.average_precision_score(y, s))


def test_undefined_scores():
    y = np.array([0, 0, 0, 0])
    got = scores(y, y, y * 1.0, np.array([0, -1, 0, 1]), np.array([0, 1, 0, 0]))
    assert all(got[k] is None for k in ("mcc", "ap", "precision", "recall", "f1", "fpr", "mcsc", "csc_attack"))
    assert got["csc_benign"] == 0.5 and got["coverage"] == 0.75 and got["changed"] == 0.25
    got = scores(np.array([0, 1, 1]), np.zeros(3), np.zeros(3))  # both classes occur, one is predicted
    assert (got["mcc"], got["precision"], got["f1"], got["recall"], got["fpr"]) == (0, 0, 0, 0, 0)


def test_mcsc_by_hand():
    y = np.array([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
    symbolic = np.array([1, 0, -1, 1, 0, 0, 0, 1, -1, -1])  # wrong, uncovered and abstained rows count as zero
    got = scores(y, y, y * 1.0, symbolic, y)
    assert (got["csc_attack"], got["csc_benign"], got["mcsc"]) == (0.5, 0.5, 0.5) and got["coverage"] == 0.7


def test_rows_that_training_knew():
    """Equal to some training row in everything but the times; -0 counts as 0 (8.3)."""
    from rulelayer.outcomes import repeated_rows
    from rulelayer.streams import Stream

    names = ("Flow Duration", "Total Fwd Packets", "Flow Bytes/s", "Fwd IAT Mean", "Idle Max", "SYN Flag Count")
    known = np.array([[1, 5, 1, 1, 1, 0], [2, 7, 2, 2, 2, 1]], np.float64)
    x = np.array([[9, 5, 9, 9, 9, -0.0], [2, 7, 2, 2, 2, 0], [0, 7, 0, 0, 0, 1], [1, 5.0000001, 1, 1, 1, 0]])
    s = Stream("t", names, known, np.zeros(2, np.uint8), known, np.zeros(2, np.uint8), x, np.zeros(4, np.uint8))
    assert repeated_rows(s).tolist() == [True, False, True, False]


def test_outcomes_on_new_rows_equal_a_plain_computation(run):
    from dataclasses import replace as changed

    _, truth, _, r, records = run
    record = records["M-drift"]
    old = np.random.default_rng(3).random(r.n) < 0.6
    got, plain = evaluate(r, record, changed(truth, repeated=old)), evaluate(r, record, truth)
    assert "new rows" not in plain["regions"]["post"] and {k: v for k, v in got["regions"]["post"].items() if k != "new rows"} == plain["regions"]["post"]
    cls, confidence, _ = r.symbolic(record)
    score, decision = fuse(probability(r.a.logit), r.a.tau, cls, confidence, r.d.lam)
    for region, part in (("pre", np.arange(r.n) < truth.boundary), ("post", np.arange(r.n) >= truth.boundary)):
        rows = part & ~old
        new = got["regions"][region]["new rows"]
        assert new["rows"] == rows.sum() and new["mcc"] == pytest.approx(metrics.matthews_corrcoef(truth.y[rows], decision[rows]))
        assert new["coverage"] == pytest.approx((cls[rows] >= 0).mean()) and new["attacks"] == truth.y[rows].sum()
        # MCC with each class weighted to its share among all rows of the region (8.3)
        y, weight = truth.y[rows], np.empty(rows.sum())
        for k in (0, 1):
            weight[y == k] = (truth.y[part] == k).sum() / (y == k).sum()
        assert new["mcc at the region's share"] == pytest.approx(metrics.matthews_corrcoef(y, decision[rows], sample_weight=weight))


def test_mcc_at_a_share_of_attacks():
    assert mcc_at(0.1, 0.95, 0.02) == pytest.approx(metrics.matthews_corrcoef([1] * 100 + [0] * 900, [1] * 95 + [0] * 5 + [1] * 18 + [0] * 882))
    assert mcc_at(0.1, 1.0, 0.0) == pytest.approx(1) and mcc_at(0.1, 0.0, 0.0) == 0 and mcc_at(0.1, None, 0.0) is None
    # the same error rates give another MCC at another share: the reason for the weights
    assert mcc_at(0.01, 0.95, 0.02) < mcc_at(0.1, 0.95, 0.02) - 0.2


def test_window_means_are_row_weighted_and_count_what_is_missing():
    assert weighted([(5_000, 0.8), (5_000, None), (2_500, 0.5)]) == {"mean": pytest.approx(0.7), "missing": 1}
    assert weighted([(5_000, None)]) == {"mean": None, "missing": 1}


def test_states_of_a_rule():
    s = lambda n, correct, agree, bar=0.80: rule_state(n, correct, agree, bar, PRIMARY)
    assert s(24, 24, 24) == "NA" and s(100, 100, 100) == "valid-faithful" and s(100, 100, 50) == "valid-unfaithful"
    assert s(100, 50, 100) == "invalid-faithful" and s(100, 50, 50) == "invalid-unfaithful" and s(100, 82, 100) == "indeterminate"
    assert s(100, 100, 100, 0.98) == "indeterminate" and s(133, 133, 133, 0.98) == "valid-faithful"


def test_validity_does_not_wait_for_fidelity():
    """A rule known to be invalid counts as invalid although its fidelity cannot be told, and the reverse."""
    axes = lambda n, correct, agree, bar=0.80: outcomes.rule_axes(n, correct, agree, bar, PRIMARY)
    assert axes(1000, 600, 900) == ("invalid", "indeterminate") and rule_state(1000, 600, 900, 0.80, PRIMARY) == "indeterminate"
    assert axes(1000, 990, 900) == ("valid", "indeterminate") and axes(100, 82, 50) == ("indeterminate", "unfaithful")
    assert axes(24, 24, 24) == ("NA", "NA")


def second_look(r, record, truth):
    """Row lists instead of arrays: who covers a row, who decides it, with what result."""
    y, n = truth.y, r.n
    p = probability(r.a.logit)
    bases = []
    for t in range(n):
        bases.append([v for v in record.versions if v.start <= t][-1])
    covers = {}
    for v in record.versions:
        for u, e in v.base.items():
            if e.state == ACTIVE:
                covers.setdefault(u, e.rule.covers(r.x))
    rows = []
    for t in range(n):
        on = [(u, e) for u, e in bases[t].base.items() if e.state == ACTIVE and covers[u][t]]
        classes = {e.rule.cls for _, e in on}
        decider = min(on, key=lambda x: (-x[1].confidence, x[1].rule.text)) if len(classes) == 1 else None
        c = decider[1].rule.cls if decider else -1
        conf = decider[1].confidence if decider else np.nan
        d = int(fuse(p[t : t + 1], r.a.tau, np.array([c]), np.array([conf]), r.d.lam)[1][0])
        rows.append({"y": int(y[t]), "n": int(p[t] >= r.a.tau), "d": d, "c": c, "by": decider[0] if decider else None,
                     "on": [(u, e.rule.cls) for u, e in on]})  # fmt: skip
    return rows


@pytest.mark.parametrize("arm", ["F", "M-drift", "M-per", "M-reb"])
def test_outcomes_equal_a_plain_second_computation(run, arm):
    _, truth, _, r, records = run
    record = records[arm]
    out, rows = evaluate(r, record, truth), second_look(r, record, truth)
    B, L = truth.boundary, SMALL.latency
    for region, part in (("pre", rows[:B]), ("post", rows[B:])):
        got = out["regions"][region]
        y, d = [x["y"] for x in part], [x["d"] for x in part]
        assert got["mcc"] == pytest.approx(metrics.matthews_corrcoef(y, d))
        assert got["coverage"] == pytest.approx(np.mean([x["c"] >= 0 for x in part]))
        assert got["changed"] == pytest.approx(np.mean([x["d"] != x["n"] for x in part]))
        share = [np.mean([x["c"] == k for x in part if x["y"] == k]) for k in (0, 1)]
        assert got["mcsc"] == pytest.approx(np.mean(share))
    # states of every rule in every window
    windows = windows_of(B, r.n, SMALL.window)
    table, valid_in, occupancy = [], [], {"pre": Counter(), "post": Counter()}  # valid_in: V alone, whatever F is
    for a, b, g in windows:
        tally = {}
        for v in record.versions:  # a rule that is active for part of the window but covers nothing is NA
            end = min([w.start for w in record.versions if w.start > v.start] + [r.n])
            if max(a, v.start) < min(b, end):
                for u, e in v.base.items():
                    if e.state == ACTIVE:
                        tally.setdefault(u, [0, 0, 0, e.rule.cls])
        for x in rows[a:b]:
            for u, c in x["on"]:
                tally[u][0] += 1
                tally[u][1] += x["y"] == c
                tally[u][2] += x["n"] == c
        states, by_itself = {}, {}
        for u, (n, good, agree, c) in tally.items():
            bar = 0.80 if c else 0.98
            if n < 25:
                states[u] = "NA"
                continue
            by_itself[u] = True if lower(good, n) >= bar else False if upper(good, n) < bar else None
            valid = "valid" if lower(good, n) >= bar else "invalid" if upper(good, n) < bar else None
            faithful = "faithful" if lower(agree, n) >= 0.9 else "unfaithful" if upper(agree, n) < 0.9 else None
            states[u] = f"{valid}-{faithful}" if valid and faithful else "indeterminate"
        occupancy[g].update(states.values())
        table.append(states)
        valid_in.append(by_itself)
        assert out["staleness"]["evidence"][len(table) - 1] == {u: [c, n, good, agree] for u, (n, good, agree, c) in tally.items()}
    s = out["staleness"]
    for g in occupancy:
        assert {k: v for k, v in s["occupancy"][g].items() if v} == dict(occupancy[g])
        shares, every = s["occupancy_share"][g], sum(occupancy[g].values())
        assert all(v == (occupancy[g][k] / every if every else None) for k, v in shares.items()) and set(shares) == set(s["occupancy"][g])
    # decisions made by invalid rules, and the net corrected decisions of RQ5
    net, bad, ruled = Counter(), 0, 0
    for w, (a, b, g) in enumerate(windows):
        if g != "post":
            continue
        for x in rows[a:b]:
            if x["by"]:
                ruled += 1
                bad += valid_in[w].get(x["by"]) is False
                key = (table[w - 1].get(x["by"], "not active"), x["y"])
                net[key] += (x["d"] == x["y"]) - (x["n"] == x["y"])
                net[key + ("rows",)] += 1
    assert s["invalid_share"]["post"] == (pytest.approx(bad / ruled) if ruled else None)
    for state, by in s["moderator"].items():
        for label, c in (("benign", 0), ("attack", 1)):
            cell = by.get(label, {"rows": 0, "net": 0})
            assert (cell["rows"], cell["net"]) == (net[state, c, "rows"], net[state, c])
    # times of every active period
    for spell in s["spells"]:
        end = spell["stop"] or r.n
        first = [b - 1 + L for (a, b, _), t in zip(windows, valid_in) if a < end and b > spell["start"] and t.get(spell["rule"]) is False]
        assert spell["first_invalid"] == (first[0] if first else None)
        if spell["withdrawn_at"] is not None:
            whole = [w for w, (_, b, _) in enumerate(windows) if b <= spell["withdrawn_at"] + 1]
            assert spell["valid_before_withdrawal"] == bool(whole and valid_in[whole[-1]].get(spell["rule"]))
        assert spell["withdrawn_at"] is None or spell["withdrawn_at"] in [t["completes"] for t in record.transactions]
    # stability
    for new, old, e in zip(record.versions[1:], record.versions, out["publications"]):
        span = range(new.start, min(new.start + SMALL.window, r.n))
        assert (e["churn"] is None) == (len(span) == 0)
        if [t for t in record.transactions if t["completes"] == new.start - 1][0]["effects"] == [] and len(span):
            assert e["churn"] == 0 and e["compatibility"] == 1
        assert old.start < new.start
    assert out["windows"][-1]["stop"] == r.n and sum(w["rows"] for w in out["windows"]) == r.n


def test_reason_of_a_demotion_follows_the_rule_that_was_replaced():
    """One candidate replaces rule a in step 1 and beats rule b in step 2: only a was replaced."""
    e = lambda kind, uid, other: SimpleNamespace(kind=kind, uid=uid, other=other)
    t = {"effects": [e("cross_class_addition", "new", "a"), e("cross_class_demotion", "a", "new"), e("cross_class_demotion", "b", "new")]}
    assert outcomes._reason("a", t) == "atomic replacement" and outcomes._reason("b", t) == "cross-class demotion"


def test_reasons_and_renewed_rules(run):
    _, truth, _, r, records = run
    reasons = Counter()
    for arm in CORE_ARMS:
        for spell in evaluate(r, records[arm], truth)["staleness"]["spells"]:
            assert (spell["reason"] is None) == (spell["stop"] is None)
            reasons[spell["reason"]] += 1
            if arm not in ("M-reb",):
                assert spell["reason"] not in ("rebuild", "renewed")
    assert reasons["quality failure"] and reasons["rebuild"]


def test_frozen_rules_are_perfectly_consistent(run):
    _, truth, _, r, records = run
    out = evaluate(r, records["F"], truth)
    assert out["regions"]["post"]["temporal_consistency"]["mean"] in (1.0, None) and out["publications"] == []
    assert evaluate(r, records["N"], truth)["regions"]["post"]["coverage"] == 0


def test_lambda_is_rescoring_only(run):
    stream, truth, a, r, records = run
    pre = a.pre(stream.dev_x)
    out = outcomes.reselected(r, {k: records[k] for k in ("F", "M-drift", "M-per")}, truth, pre, stream.dev_y)
    assert set(out) == {"0.5", "0.7", "0.9"} and all(0.01 <= v["threshold"] <= 0.99 for v in out.values())
    n = evaluate(r, records["N"], truth)["regions"]["post"]["mcc"]
    assert evaluate(r, records["F"], truth, lam=1.0)["regions"]["post"]["mcc"] == n  # all weight on the detector
    log = outcomes.detector_log(r, truth)
    assert log["admitted"] == len(r.initial()[0]) and all(u["after_boundary"] == u["clock"] - truth.boundary for u in log["updates"])


def test_costs_and_events_are_reported(run):
    _, truth, _, r, records = run
    out = evaluate(r, records["M-drift"], truth)
    done = [t for t in records["M-drift"].transactions if t["completed"]]
    assert out["lifecycle"]["candidates_evaluated"] == sum(t["candidates"] for t in done)
    assert out["lifecycle"]["detector_changed_during"] == sum(t["detector_changed"] for t in done)
    assert set(out["seconds"]) == {"wall", "cpu", "evidence wall", "evidence cpu"} and out["seconds"]["evidence wall"] > 0
    rebuilt = evaluate(r, records["M-reb"], truth)["lifecycle"]
    assert rebuilt["published_empty"] == sum(n == 0 for n in rebuilt["active_rules"][1:])
    events = outcomes.detector_log(r, truth)["input_monitor"]
    opened = [t["clock"] for t in records["M-lf"].transactions]
    assert set(opened) <= {e["clock"] for e in events}


def test_evaluating_changes_nothing(run):
    _, truth, a, r, records = run
    before = a.digest()
    first = evaluate(r, records["M-reb"], truth)
    assert evaluate(r, records["M-reb"], truth) | {"seconds": 0} == first | {"seconds": 0} and a.digest() == before
