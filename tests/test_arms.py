"""Phase B: identities between arms, isolation, and a slow row-by-row reference (protocol 3-5, 10)."""
import inspect
from dataclasses import replace

import numpy as np
import pytest
from conftest import SMALL, small_run

from rulelayer import arms, lifecycle, monitors, rules, trajectory
from rulelayer.arms import GROUPS_OF, Replay, fuse, layer, replay
from rulelayer.detector import probability
from rulelayer.lifecycle import ACTIVE, GROUP_OF, Entry, UnmappedEffect, Validation
from rulelayer.monitors import input_shift_events
from rulelayer.rules import Rule
from rulelayer.settings import ALL_GROUPS, ATTACK, BENIGN, COALITIONS, CORE_ARMS, coalition_name


def hybrid(r, record, lam=None):
    cls, confidence, _ = r.symbolic(record)
    return fuse(probability(r.a.logit), r.a.tau, cls, confidence, r.d.lam if lam is None else lam)


def layers(record):
    """What an arm published: per version the rules that take part, with their confidence."""
    return [(v.start, {(u, e.rule.text, e.confidence) for u, e in v.base.items() if e.state == ACTIVE}) for v in record.versions]


# ---------------------------------------------------------------- the arms are what they claim to be
def test_mapping_of_arms_to_groups():
    assert GROUPS_OF["F"] == frozenset() and GROUPS_OF["M-drift"] == ALL_GROUPS
    assert len({GROUPS_OF[coalition_name(c)] for c in COALITIONS}) == 16


def test_all_groups_off_is_f_row_by_row(run):
    """Run the operator with every group off, on M-drift's clocks, and compare with F."""
    *_, r, records = run
    off = operator_run(r, "M-drift", frozenset())
    assert len(off.versions) > 1  # there was something to publish
    for a, b in zip(hybrid(r, off), hybrid(r, records["F"])):
        assert (a == b).all()
    assert all(v[1] == layers(records["F"])[0][1] for v in layers(off))
    assert all(t["effects"] == [] for t in off.transactions)


def test_all_groups_on_is_m_drift_row_by_row(run):
    *_, r, records = run
    on = operator_run(r, "M-drift", ALL_GROUPS)
    assert layers(on) == layers(records["M-drift"])
    for a, b in zip(hybrid(r, on), hybrid(r, records["M-drift"])):
        assert (a == b).all()


def operator_run(r, clocks_of, groups):
    arms.GROUPS_OF["test"] = groups
    original = r.clocks
    r.clocks = lambda arm: original(clocks_of if arm == "test" else arm)
    try:
        return r.run("test")
    finally:
        del arms.GROUPS_OF["test"], r.clocks


def test_reactivation_alone_can_do_nothing(run):
    """G_re without G_wd and G_add equals the same coalition without G_re (3)."""
    *_, r, records = run
    for with_re, without in (("K-re", "F"), ("K-re+cr", "K-cr")):
        assert layers(records[with_re])[-1][1] == layers(records[without])[-1][1]
        assert all((a == b).all() for a, b in zip(hybrid(r, records[with_re]), hybrid(r, records[without])))


def test_knockouts_see_identical_evidence(run):
    *_, r, records = run
    family = [records[a] for a in CORE_ARMS if a == "M-drift" or a.startswith("K-")]
    assert len(family) == 15
    for k, first in enumerate(records["M-drift"].transactions):
        same = [f.transactions[k] for f in family]
        for key in ("clock", "completes", "leaves", "candidates", "completed", "checkpoint", "detector_changed"):
            assert len({t[key] for t in same}) == 1
        shared = [u for u in first["evidence"] if u.startswith(f"{first['clock']}:") or u.startswith("r0:")]
        for u in shared:  # the same rule has the same evidence and verdict wherever it is known
            assert len({(t["evidence"][u], t["verdicts"][u]) for t in same if u in t["evidence"]}) == 1


def test_effects_belong_to_the_groups_of_the_arm(run):
    *_, records = run
    for name, record in records.items():
        used = {GROUP_OF.get(e.kind, e.kind) for t in record.transactions for e in t["effects"]}
        assert used <= ({"rebuilt"} if name == "M-reb" else GROUPS_OF.get(name, frozenset()))


def test_an_unmapped_effect_stops_the_run(run, monkeypatch):
    *_, r, records = run
    if not any(t["effects"] for t in records["M-drift"].transactions):
        pytest.skip("nothing was published in this run")
    for name in {e.kind for t in records["M-drift"].transactions for e in t["effects"]}:
        monkeypatch.setitem(lifecycle.GROUP_OF, name, "nobody")
        with pytest.raises(UnmappedEffect):
            r.run("M-drift")
        monkeypatch.undo()


def test_neural_arm_has_no_rules_and_rebuilt_empty_layers_equal_it(run):
    _, _, a, r, records = run
    score, decision = hybrid(r, records["N"])
    assert (decision == a.neural).all() and (score == probability(a.logit)).all()
    record = records["M-reb"]
    cls, _, version = r.symbolic(record)
    for i, v in enumerate(record.versions):
        if not any(e.state == ACTIVE for e in v.base.values()):
            assert (hybrid(r, record)[1][version == i] == a.neural[version == i]).all()


def test_m_reb_without_any_passing_candidate_is_the_detector_alone(run):
    _, _, a, r, _ = run
    base = r.initial()[0]
    if not base:
        pytest.skip("no initial rules")
    clock = r.clocks("M-per")[0][0].clock
    seen = r.opportunity(clock).validation
    out = lifecycle.rebuild(base, {}, seen, 0, SMALL)
    cls, confidence, *_ = layer(out.base, r.covers, 0, r.n)
    assert (cls == -1).all()
    assert (fuse(probability(a.logit), a.tau, cls, confidence, 0.5)[1] == a.neural).all()


def test_the_trajectory_is_left_as_it_was(run):
    stream, _, a, _, records = run
    before = a.digest()
    _, again = replay(stream, a, SMALL, CORE_ARMS)
    assert a.digest() == before and all(layers(again[k]) == layers(records[k]) for k in CORE_ARMS)


def test_order_and_choice_of_arms_do_not_matter(run):
    stream, _, a, _, records = run
    r = Replay(stream, a, SMALL)
    for arm in ("K-wd", "M-per", "M-drift"):
        assert layers(r.run(arm)) == layers(records[arm])


# ---------------------------------------------------------------- fusion
def test_agreement_is_never_overturned_and_a_rule_can_change_a_decision():
    rng = np.random.default_rng(0)
    changed = 0
    for tau in np.arange(1, 100) / 100:
        p = np.r_[rng.random(300), tau, np.nextafter(tau, 0), np.nextafter(tau, 1), 0, 1, 0.5]
        c = rng.choice([0.0, 0.3, 0.5, 0.8, 0.98, 0.999999, 1.0], len(p))
        for lam in (0.5, 0.7, 0.9):
            for cls in (BENIGN, ATTACK):
                score, decision = fuse(p, tau, np.full(len(p), cls), c, lam)
                agree = (p >= tau) == cls
                assert (decision[agree] == cls).all()
                changed += int((decision[~agree] == cls).sum())
                symbolic = (score - lam * p) / (1 - lam)
                assert (symbolic >= tau - 1e-9).all() if cls else (symbolic <= tau + 1e-9).all()
    assert changed > 0


def test_symbolic_score():
    one = lambda cls, c: fuse([0.5], 0.4, np.array([cls]), np.array([c]), 0.5)[0][0]
    assert one(ATTACK, 0.9) == pytest.approx(0.5 * 0.5 + 0.5 * (0.4 + 0.6 * 0.8))
    assert one(BENIGN, 0.9) == pytest.approx(0.5 * 0.5 + 0.5 * (0.4 - 0.4 * 0.8))
    assert one(ATTACK, 0.2) == one(BENIGN, 0.5) == pytest.approx(0.45)  # no confidence: exactly at tau
    assert fuse([0.5], 0.4, np.array([-1]), np.array([np.nan]), 0.5)[0][0] == 0.5


def test_conflict_abstains_and_the_most_confident_rule_decides():
    x = np.arange(10, dtype=np.float32)[:, None]
    rule = lambda cls, a: Rule(cls, ((0, "<=", float(a)),))
    base = {
        "a": Entry(rule(ATTACK, 5), ACTIVE, 0.8), "b": Entry(rule(ATTACK, 3), ACTIVE, 0.9),
        "c": Entry(rule(BENIGN, 1), ACTIVE, 0.99), "d": Entry(rule(BENIGN, 9), "demoted", 0.99),
    }  # fmt: skip
    cls, confidence, decider, names = layer(base, lambda r: r.covers(x), 0, 10)
    assert cls.tolist() == [-1, -1, 1, 1, 1, 1, -1, -1, -1, -1]
    assert confidence[2:6].tolist() == [0.9, 0.9, 0.8, 0.8] and [names[i] for i in decider[2:6]] == ["b", "b", "a", "a"]


# ---------------------------------------------------------------- the slow reference
def by_hand(stream, a, d, arm, r):
    """One arm, row by row: a rule layer that sees rows arrive and labels being released."""
    x, n = a.pre(stream.x), len(stream)
    arrived, known, neural = [], {}, []
    base = {} if arm == "N" else r.initial()[0]
    events = {e.clock: e for e in {"M-lf": r.shift_events}.get(arm, lambda: a.updates)()}
    fixed = {e.clock for e in r.clocks("M-per")[0]} if arm == "M-per" else set()
    held, pending, opened, decisions, published = None, None, 0, [], []
    for t in range(n):
        arrived.append(x[t])
        p = float(probability(a.logit[t]))
        neural.append(int(p >= a.tau))
        holding = {0: [], 1: []}
        for e in base.values():
            if e.state == ACTIVE and all(
                float(x[t][j]) <= b if op == "<=" else float(x[t][j]) > b for j, op, b in e.rule.conditions
            ):
                holding[e.rule.cls].append(e.confidence)
        if bool(holding[0]) != bool(holding[1]):
            c = 1 if holding[1] else 0
            u = min(max((max(holding[c]) - 0.5) / 0.5, 0), 1)
            s = a.tau + (1 - a.tau) * u if c else a.tau - a.tau * u
            decisions.append((d.lam * p + (1 - d.lam) * s, c))
        else:
            decisions.append((p, -1))
        if t - d.latency >= 0:
            known[t - d.latency] = int(stream.y[t - d.latency])
        if pending and len(known) == pending["last"] + 1:  # the last validation label has just come
            rows = range(pending["clock"] + 1, pending["last"] + 1)
            seen = Validation(np.array([arrived[i] for i in rows]), np.array([known[i] for i in rows]), np.array([neural[i] for i in rows]))
            if arm == "M-reb":
                base = lifecycle.rebuild(base, pending["candidates"], seen, t, d).base
            else:
                base = lifecycle.operate(base, pending["candidates"], seen, GROUPS_OF[arm], t, d).base
            published.append(t)
            pending = None
        if t in events and arm not in ("N", "F", "M-per"):
            held = events[t]
        due = t in fixed or (held is not None and pending is None and len(known) >= d.generation_rows)
        if due and opened < d.cap:
            held, opened = None, opened + 1
            k = max(i for i, s in enumerate(a.starts) if s <= t + 1)  # the checkpoint for the next row
            rows = range(len(known) - d.generation_rows, len(known))
            gx, gy = np.array([arrived[i] for i in rows]), np.array([known[i] for i in rows])
            decided = a.detectors[k].decisions(gx, a.tau)
            seeds = (r._seed("candidate-attribution", t), r._seed("candidate-tree", t))
            leaves = rules.distil(a.detectors[k], gx, decided, gy, seeds, d)
            good = {}
            for i, rule in enumerate(leaves):
                m = rule.covers(gx)
                share = lambda v: (v[m] == rule.cls).mean() if m.any() else 0
                if m.sum() >= 25 and share(gy) >= (0.80 if rule.cls else 0.98) and share(decided) >= 0.90:
                    good[f"{t}:{i}"] = rule
            pending = {"clock": t, "last": t + d.validation_rows, "candidates": good}
    return decisions, published


@pytest.mark.parametrize("arm", ["M-drift", "M-per", "M-lf", "M-reb", "K-wd+cr"])
def test_every_arm_equals_the_row_by_row_version(run, arm):
    stream, _, a, r, records = run
    decisions, published = by_hand(stream, a, SMALL, arm, r)
    cls, _, _ = r.symbolic(records[arm])
    score, _ = hybrid(r, records[arm])
    assert [c for _, c in decisions] == cls.tolist()
    assert np.allclose([s for s, _ in decisions], score, atol=1e-12)
    assert published == [t["completes"] for t in records[arm].transactions if t["completed"]]


# ---------------------------------------------------------------- nothing looks ahead
def test_arms_do_not_look_ahead():
    cut = 8_200
    stream, _, a, r, records = small_run("variant", 1)
    x, y = stream.x.copy(), stream.y.copy()
    x[cut + 1 :] = x[cut + 1 :][::-1] * 2
    y[cut - SMALL.latency + 1 :] ^= 1
    other = replace(stream, x=x, y=y)
    r2, records2 = replay(other, trajectory.record(other, 1, SMALL), SMALL, CORE_ARMS)
    for arm in CORE_ARMS:
        past = lambda rec: [(s, l) for s, l in layers(rec) if s <= cut + 1]
        assert past(records[arm]) == past(records2[arm]), arm
        assert (hybrid(r, records[arm])[1][: cut + 1] == hybrid(r2, records2[arm])[1][: cut + 1]).all()
    assert len(past(records["M-per"])) > 1


def test_no_component_of_the_system_mentions_the_boundary_or_the_evaluator():
    for module in (arms, lifecycle, monitors, rules, trajectory):
        source = inspect.getsource(module)
        assert "boundary" not in source.lower() and "Truth" not in source and "outcomes" not in source


# ---------------------------------------------------------------- factor modules of phase B
@pytest.mark.parametrize("change", [dict(provenance="P1o"), dict(provenance="P2"), dict(accept_all=True),
                                    dict(generation_rows=500, validation_rows=500)], ids=str)  # fmt: skip
def test_factor_modules_run_on_the_same_trajectory(run, change):
    stream, _, a, core, records = run
    d = replace(SMALL, **change)
    r, got = replay(stream, a, d, ("F", "M-drift", "M-per"))
    assert [t["clock"] for t in got["M-per"].transactions] == [t["clock"] for t in records["M-per"].transactions]
    if change.get("provenance") != "P2" and "provenance" not in change:
        assert layers(got["F"]) == layers(records["F"])  # R0 is the same
    if change.get("accept_all"):
        assert all(t["candidates"] == t["leaves"] for t in got["M-per"].transactions)


def test_p2_layers_do_not_depend_on_the_detector(run, monkeypatch):
    stream, _, a, *_ = run
    d = replace(SMALL, provenance="P2")
    _, before = replay(stream, a, d, ("F", "M-per"))
    flipped = replace(a, logit=-a.logit)
    monkeypatch.setattr(rules, "attribution_ranking", lambda *_: pytest.fail("P2 asked for an attribution"))
    _, after = replay(stream, flipped, d, ("F", "M-per"))
    assert layers(before["F"]) == layers(after["F"]) and layers(before["M-per"]) == layers(after["M-per"])


def test_statistic_of_the_label_free_monitor_uses_no_label(run):
    stream, _, a, r, _ = run
    wrong = Replay(replace(stream, y=1 - stream.y, train_y=1 - stream.train_y, dev_y=1 - stream.dev_y), a, SMALL)
    assert wrong.shift_events() == r.shift_events() and input_shift_events([0.5] * 100, SMALL) == []
