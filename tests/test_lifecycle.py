"""The lifecycle operator, step by step, on hand-made validation evidence (protocol 3, 5.6).

Rules here cover fixed sets of rows: feature j of row i is 1 if rule j covers row i, else 0.
"""
from dataclasses import replace

import numpy as np
import pytest

from rulelayer.lifecycle import (
    ACTIVE, DEMOTED, DROPPED, GROUP_OF, RETIRED, Effect, Entry, UnmappedEffect, Validation, audit, operate, rebuild,
)  # fmt: skip
from rulelayer.rules import Rule, lower, upper
from rulelayer.settings import ALL_GROUPS, ATTACK, BENIGN, COALITIONS, PRIMARY, coalition_name

N = 4_000


class World:
    """Builds rules with chosen rows. Rows 0-1999 are attacks, rows 2000-3999 are benign; the
    detector is right everywhere unless told otherwise."""

    def __init__(self):
        self.columns, self.y = [], np.r_[np.ones(2000, np.int8), np.zeros(2000, np.int8)]
        self.neural = self.y.copy()

    def rule(self, cls, *spans):
        column = np.zeros(N, np.float32)
        for a, b in spans:
            column[a:b] = 1
        self.columns.append(column)
        return Rule(cls, ((len(self.columns) - 1, ">", 0.5),))

    def seen(self):
        return Validation(np.array(self.columns).T, self.y, self.neural)


def go(world, base, candidates, groups=ALL_GROUPS, d=PRIMARY):
    base = {u: e if isinstance(e, Entry) else Entry(e, ACTIVE, 0.9) for u, e in base.items()}
    return operate(base, candidates, world.seen(), groups, now=100, d=d), base


def kinds(out):
    return [(e.kind, e.uid, e.other) for e in out.effects]


def states(out):
    return {u: e.state for u, e in out.base.items()}


# ---------------------------------------------------------------- step 1
def test_same_rule_is_discarded_if_the_old_one_stands():
    w = World()
    old, new = w.rule(ATTACK, (0, 1000)), w.rule(ATTACK, (0, 1010))
    out, _ = go(w, {"old": old}, {"new": new})
    assert states(out) == {"old": ACTIVE} and [k for k, *_ in kinds(out)] == ["confidence_refreshed"]


def test_same_rule_replaces_a_failed_one():
    w = World()
    w.neural[:300] = 0  # the detector no longer calls these attacks: both rules lose fidelity ...
    old = w.rule(ATTACK, (0, 1000))
    out, _ = go(w, {"old": old}, {"new": w.rule(ATTACK, (0, 1000))})
    assert states(out) == {"old": DEMOTED}  # ... so the candidate fails as well and nothing replaces it
    w = World()
    w.neural[:120] = 0  # 88% against 90%: old fails on 1,000 rows, new passes on 1,040
    old, new = w.rule(ATTACK, (0, 1000)), w.rule(ATTACK, (30, 1000), (1000, 1050))
    w.neural[:] = w.y
    w.neural[:30], w.neural[30:112] = 0, 0
    out, _ = go(w, {"old": old}, {"new": new}, d=replace(PRIMARY, bar_fidelity=0.905))
    # J = 970 / 1050 = 0.92, so this pair is "related", not "same": the failed one is still replaced
    assert states(out)["old"] == DEMOTED


def test_related_rule_is_replaced_only_by_a_better_one():
    w = World()
    old = w.rule(ATTACK, (0, 1000), (2000, 2050))  # 95% precise
    worse, better = w.rule(ATTACK, (0, 700), (2000, 2050)), w.rule(ATTACK, (0, 700))
    w.neural[2000:2050] = 1
    out, _ = go(w, {"old": old}, {"worse": worse})
    assert states(out) == {"old": ACTIVE}
    out, _ = go(w, {"old": old}, {"better": better})
    assert states(out) == {"old": DEMOTED, "better": ACTIVE}
    assert kinds(out)[:2] == [("refined", "better", "old"), ("refined_predecessor", "old", "better")]
    assert out.base["old"].streak == 0  # replaced without failing
    assert out.base["better"].confidence == lower(700, 700) and out.base["better"].active_from == 101


def test_candidate_replaces_a_failed_rule_of_the_other_class():
    w = World()
    old = w.rule(BENIGN, (0, 1000))  # a benign rule on rows that are attacks now
    out, _ = go(w, {"old": old}, {"new": w.rule(ATTACK, (0, 900))})
    assert kinds(out) == [("cross_class_addition", "new", "old"), ("cross_class_demotion", "old", "new")]
    assert states(out) == {"old": DEMOTED, "new": ACTIVE} and out.base["old"].streak == 1


def test_unrelated_candidate_is_added_and_a_failing_one_is_not():
    w = World()
    old = w.rule(ATTACK, (0, 1000))
    out, _ = go(w, {"old": old}, {"new": w.rule(BENIGN, (2000, 3000)), "bad": w.rule(BENIGN, (1000, 3000))})
    assert states(out) == {"old": ACTIVE, "new": ACTIVE} and "bad" not in out.base


def test_each_candidate_sees_what_the_previous_one_left():
    w = World()
    big, twin = w.rule(ATTACK, (0, 1000)), w.rule(ATTACK, (0, 990))
    out, _ = go(w, {}, {"a": twin, "b": big})
    assert states(out) == {"b": ACTIVE}  # b comes first: more coverage gives the higher bound; a is then the same rule


def test_largest_overlap_decides_among_several_matches():
    w = World()
    left, right = w.rule(ATTACK, (0, 600)), w.rule(ATTACK, (400, 1200))
    new = w.rule(ATTACK, (300, 1200))  # J with right 800/900, with left 300/1200
    out, _ = go(w, {"left": left, "right": right}, {"new": new})
    assert states(out) == {"left": ACTIVE, "right": DEMOTED, "new": ACTIVE}


# ---------------------------------------------------------------- step 2
def test_contained_rule_is_merged_into_the_larger():
    w = World()
    out, _ = go(w, {"small": w.rule(ATTACK, (0, 300)), "large": w.rule(ATTACK, (10, 1000))}, {})
    assert ("merge_consolidation", "large", "small") in kinds(out) and ("merged", "small", "large") in kinds(out)
    assert states(out) == {"small": DEMOTED, "large": ACTIVE}


def test_merge_keeps_the_confidence_and_needs_two_passes():
    w = World()
    base = {"small": Entry(w.rule(ATTACK, (0, 20)), ACTIVE, 0.85), "large": Entry(w.rule(ATTACK, (0, 1000)), ACTIVE, 0.85)}
    out, _ = go(w, base, {}, groups={"add"})
    assert states(out) == {"small": ACTIVE, "large": ACTIVE}  # 20 rows are undecided, not passed
    w = World()
    base = {"small": Entry(w.rule(ATTACK, (0, 40)), ACTIVE, 0.85), "large": Entry(w.rule(ATTACK, (0, 1000)), ACTIVE, 0.85)}
    out, _ = go(w, base, {}, groups={"add"})
    assert states(out) == {"small": DEMOTED, "large": ACTIVE} and out.base["large"].confidence == 0.85


def test_with_equal_coverage_the_later_rule_is_merged():
    w = World()
    a, b = w.rule(ATTACK, (0, 1000)), w.rule(ATTACK, (0, 1000))  # equal in all but the text
    out, _ = go(w, {"b": b, "a": a}, {})
    assert a.text < b.text and states(out) == {"b": DEMOTED, "a": ACTIVE}


def test_failed_rule_of_the_other_class_is_demoted_in_step_2():
    w = World()
    out, _ = go(w, {"good": w.rule(ATTACK, (0, 1000)), "bad": w.rule(BENIGN, (0, 900))}, {}, groups={"add"})
    assert kinds(out) == [("cross_class_demotion", "bad", "good")] and states(out)["bad"] == DEMOTED


# ---------------------------------------------------------------- step 3
def test_withdrawal_and_retirement():
    w = World()
    bad = w.rule(BENIGN, (0, 1000))
    out, _ = go(w, {"bad": bad}, {})
    assert kinds(out) == [("quality_failed", "bad", None)] and out.base["bad"].streak == 1
    again, _ = go(w, out.base, {})
    assert kinds(again) == [("retired", "bad", None)] and again.base["bad"].streak == 2
    third, _ = go(w, again.base, {})
    assert kinds(third) == [] and states(third) == {"bad": RETIRED}


def test_undecided_changes_nothing():
    w = World()
    base = {"a": Entry(w.rule(BENIGN, (0, 20)), ACTIVE, 0.99), "b": Entry(w.rule(BENIGN, (0, 20)), DEMOTED, 0.99, 1)}
    out, before = go(w, base, {})
    assert out.base == before and out.effects == []


def test_suppressed_withdrawal_leaves_no_trace_but_a_note():
    w = World()
    base = {"bad": w.rule(BENIGN, (0, 1000)), "out": Entry(w.rule(BENIGN, (0, 1000)), DEMOTED, 0.9)}
    out, before = go(w, base, {}, groups={"re", "cr"})
    assert out.notes == [("withdrawal_suppressed", "bad")]
    assert {u: e.streak for u, e in out.base.items()} == {"bad": 0, "out": 0} and states(out)["bad"] == ACTIVE


# ---------------------------------------------------------------- step 4
@pytest.mark.parametrize("state", [DEMOTED, RETIRED])
def test_reactivation(state):
    w = World()
    base = {"r": Entry(w.rule(ATTACK, (0, 1000)), state, 0.7, 2)}
    out, _ = go(w, base, {})
    assert kinds(out) == [("reactivated", "r", None)]
    assert out.base["r"] == Entry(base["r"].rule, ACTIVE, lower(1000, 1000), 0, 101)


def test_a_pass_clears_the_streak_even_if_the_rule_stays_out():
    w = World()
    base = {"r": Entry(w.rule(ATTACK, (0, 1000)), DEMOTED, 0.7, 1), "twin": w.rule(ATTACK, (0, 1000))}
    out, _ = go(w, base, {})
    assert states(out) == {"r": DEMOTED, "twin": ACTIVE} and out.base["r"].streak == 0
    assert ("reactivation_blocked", "r") in out.notes


def test_a_rule_covered_by_an_active_one_stays_out():
    w = World()
    base = {"r": Entry(w.rule(ATTACK, (0, 100)), DEMOTED, 0.7), "big": w.rule(ATTACK, (3, 1000))}  # J = 0.1
    assert states(go(w, base, {})[0])["r"] == DEMOTED


def test_a_rule_replaced_in_this_step_does_not_return_in_the_same_step():
    w = World()
    old, new = w.rule(ATTACK, (0, 600)), w.rule(ATTACK, (0, 1000))
    out, _ = go(w, {"old": old}, {"new": new})
    assert states(out) == {"old": DEMOTED, "new": ACTIVE} and "reactivated" not in [k for k, *_ in kinds(out)]


# ---------------------------------------------------------------- step 5 and conflicts
def test_refresh_reaches_undecided_rules_but_not_new_or_hardly_covered_ones():
    w = World()
    base = {"u": w.rule(BENIGN, (2000, 2100)), "few": w.rule(BENIGN, (3000, 3024))}
    out, _ = go(w, base, {"new": w.rule(ATTACK, (0, 1000))}, groups={"add", "cr"})
    assert ("confidence_refreshed", "u", None) in kinds(out) and out.base["u"].confidence == lower(100, 100)
    assert out.base["few"].confidence == 0.9 and ("confidence_refreshed", "new", None) not in kinds(out)


def test_conflict_is_recorded_with_addition_only():
    w = World()
    base = {"a": w.rule(ATTACK, (0, 1000), (2000, 2020)), "b": w.rule(BENIGN, (2000, 3800))}
    found = lambda g: [k for k, *_ in kinds(go(w, base, {}, groups=g)[0]) if k.startswith("unresolved")]
    assert found({"add"}) == ["unresolved_cross_class_conflict"] and found({"wd", "re", "cr"}) == []


# ---------------------------------------------------------------- accept-all
def test_accept_all():
    d = replace(PRIMARY, accept_all=True)
    w = World()
    old, bad = w.rule(ATTACK, (0, 1000)), w.rule(ATTACK, (0, 1000), (2000, 2030))
    empty = w.rule(BENIGN)
    out, _ = go(w, {"old": old}, {"bad": bad, "empty": empty}, d=d)
    assert states(out) == {"old": DEMOTED, "bad": ACTIVE, "empty": ACTIVE}
    assert out.base["empty"].confidence == 0.5 and out.base["bad"].confidence == lower(1000, 1030)
    w = World()
    out, _ = go(w, {"stale": w.rule(BENIGN, (0, 1000))}, {}, d=d)
    assert states(out) == {"stale": DEMOTED}  # withdrawal of incumbents still applies


# ---------------------------------------------------------------- all 16 coalitions on every step at once
def busy_world():
    """One validation in which every group has something to do."""
    w = World()
    base = {
        "fails": Entry(w.rule(BENIGN, (1000, 1400)), ACTIVE, 0.99),
        "failed-before": Entry(w.rule(BENIGN, (1400, 1500)), DEMOTED, 0.99, 1),
        "returns": Entry(w.rule(ATTACK, (1600, 1900)), DEMOTED, 0.8, 1),
        "stands": Entry(w.rule(BENIGN, (2000, 2600)), ACTIVE, 0.985),
        "small": Entry(w.rule(BENIGN, (2050, 2300)), ACTIVE, 0.985),
        "improvable": Entry(w.rule(ATTACK, (0, 300), (3900, 3910)), ACTIVE, 0.85),
    }
    w.neural[3900:3910] = 1
    candidates = {"new": w.rule(BENIGN, (3000, 3500)), "better": w.rule(ATTACK, (0, 310))}
    return w, base, candidates


@pytest.mark.parametrize("groups", COALITIONS, ids=coalition_name)
def test_every_coalition_publishes_only_its_own_groups(groups):
    w, base, candidates = busy_world()
    out, before = go(w, base, candidates, groups=groups)
    assert {GROUP_OF[k] for k, *_ in kinds(out)} == set(groups)  # each group acts, and no other one
    s = states(out)
    assert (s.get("new") == ACTIVE) == ("add" in groups) and (s["small"] == DEMOTED) == ("add" in groups)
    assert (s["fails"] == DEMOTED) == ("wd" in groups) and (s["failed-before"] == RETIRED) == ("wd" in groups)
    assert (s["returns"] == ACTIVE) == ("re" in groups)
    assert (out.base["stands"].confidence != 0.985) == ("cr" in groups)
    if not groups:
        # nothing is published; only the memory of a passed rule's failures is cleared
        assert out.effects == [] and {u: e.state for u, e in before.items()} == s
        assert all(out.base[u].confidence == before[u].confidence for u in before)
    assert (("withdrawal_suppressed", "fails") in out.notes) == ("wd" not in groups)
    assert (out.base["fails"].streak == 1) == ("wd" in groups)


def test_evidence_and_verdicts_do_not_depend_on_the_coalition():
    w, base, candidates = busy_world()
    results = [go(w, base, candidates, groups=g)[0] for g in COALITIONS]
    assert all(r.verdicts == results[0].verdicts and r.evidence == results[0].evidence for r in results)


# ---------------------------------------------------------------- unmapped effects
def test_an_effect_outside_the_mapping_fails():
    w, base, _ = busy_world()
    changed = dict(base, stands=replace(base["stands"], state=DEMOTED))
    with pytest.raises(UnmappedEffect):  # nobody published it
        audit(base, changed, [], ALL_GROUPS)
    with pytest.raises(UnmappedEffect):  # a name nobody knows
        audit(base, changed, [Effect("tidied_up", "stands")], ALL_GROUPS)
    with pytest.raises(UnmappedEffect):  # a known effect whose group is off
        audit(base, changed, [Effect("quality_failed", "stands")], ALL_GROUPS - {"wd"})
    with pytest.raises(UnmappedEffect):  # a known effect that does not explain this change
        audit(base, changed, [Effect("confidence_refreshed", "stands")], ALL_GROUPS)
    audit(base, changed, [Effect("quality_failed", "stands")], ALL_GROUPS)


@pytest.mark.parametrize("change", [
    lambda b: {k: v for k, v in b.items() if k != "stands"},
    lambda b: dict(b, ghost=b["stands"]),
    lambda b: dict(b, stands=replace(b["stands"], confidence=0.5)),
    lambda b: dict(b, stands=replace(b["stands"], rule=b["fails"].rule)),
])  # fmt: skip
def test_silent_changes_are_caught(change):
    _, base, _ = busy_world()
    with pytest.raises(UnmappedEffect):
        audit(base, change(base), [], ALL_GROUPS)


def test_streak_does_not_advance_without_withdrawal():
    _, base, _ = busy_world()
    with pytest.raises(UnmappedEffect):
        audit(base, dict(base, stands=replace(base["stands"], streak=1)), [], frozenset({"add"}))


# ---------------------------------------------------------------- M-reb
def test_rebuild_publishes_one_effect_and_replaces_everything():
    w, base, candidates = busy_world()
    out = rebuild(base, dict(candidates, bad=w.rule(BENIGN, (0, 500))), w.seen(), 100, PRIMARY)
    assert [e.kind for e in out.effects] == ["rebuilt"]
    assert {u for u, e in out.base.items() if e.state == ACTIVE} == {"new", "better"}
    assert all(out.base[u].state == DROPPED for u, e in base.items() if e.state == ACTIVE)
    with pytest.raises(UnmappedEffect):
        audit(base, out.base, [Effect("rebuilt", "layer"), Effect("new_addition", "new")], frozenset())


def test_rebuild_may_leave_an_empty_layer():
    w, base, _ = busy_world()
    out = rebuild(base, {}, w.seen(), 100, PRIMARY)
    assert not [e for e in out.base.values() if e.state == ACTIVE]


# ---------------------------------------------------------------- against a slow literal version
def literal(base, candidates, x, y, neural, groups, now, d):
    """Section 5.6 written again as plainly as possible, row sets as Python sets."""
    everything = {u: e.rule for u, e in base.items()} | candidates
    rows = {u: set(np.flatnonzero(r.covers(x)).tolist()) for u, r in everything.items()}
    good = {u: sum(y[i] == everything[u].cls for i in rows[u]) for u in rows}
    agree = {u: sum(neural[i] == everything[u].cls for i in rows[u]) for u in rows}
    low, verdict = {}, {}
    for u, r in everything.items():
        n, bar = len(rows[u]), 0.80 if r.cls else 0.98
        low[u] = lower(good[u], n)
        if n < 25:
            verdict[u] = "undecided"
        elif low[u] >= bar and lower(agree[u], n) >= 0.90 and len(r.conditions) <= 4:
            verdict[u] = "passed"
        elif upper(good[u], n) < bar or upper(agree[u], n) < 0.90:
            verdict[u] = "failed"
        else:
            verdict[u] = "undecided"
    place = lambda u: (-low[u], -len(rows[u]), everything[u].text)
    jac = lambda a, b: len(rows[a] & rows[b]) / len(rows[a] | rows[b]) if rows[a] | rows[b] else 0
    state = {u: e.state for u, e in base.items()}
    conf = {u: e.confidence for u, e in base.items()}
    streak = {u: e.streak for u, e in base.items()}
    for u in base:
        if verdict[u] == "passed":
            streak[u] = 0
        if verdict[u] == "failed" and "wd" in groups:
            streak[u] += 1
    act = lambda: sorted([u for u in state if state[u] == ACTIVE], key=place)
    if "add" in groups:
        for c in sorted([c for c in candidates if verdict[c] == "passed"], key=place):
            enter = False
            same = [u for u in act() if everything[u].cls == everything[c].cls and jac(c, u) >= 0.95]
            near = [u for u in act() if everything[u].cls == everything[c].cls and 0.5 <= jac(c, u) < 0.95]
            foe = [u for u in act() if everything[u].cls != everything[c].cls and jac(c, u) >= 0.5 and verdict[u] == "failed"]
            if same:
                u = max(same, key=lambda u: jac(c, u))
                if verdict[u] == "failed":
                    state[u], enter = DEMOTED, True
            elif near:
                u = max(near, key=lambda u: jac(c, u))
                if verdict[u] == "failed" or low[c] > low[u]:
                    state[u], enter = DEMOTED, True
            elif foe:
                state[max(foe, key=lambda u: jac(c, u))], enter = DEMOTED, True
            else:
                enter = True
            if enter:
                state[c], conf[c], streak[c] = ACTIVE, low[c], 0
        for a, b in [(a, b) for i, a in enumerate(act()) for b in act()[i + 1 :]]:
            if state[a] == state[b] == ACTIVE:
                if everything[a].cls == everything[b].cls:
                    s, g = (a, b) if len(rows[a]) < len(rows[b]) else (b, a)
                    if verdict[a] == verdict[b] == "passed" and len(rows[s] & rows[g]) >= 0.95 * len(rows[s]):
                        state[s] = DEMOTED
                elif {verdict[a], verdict[b]} == {"passed", "failed"} and jac(a, b) >= 0.5:
                    state[a if verdict[a] == "failed" else b] = DEMOTED
    if "wd" in groups:
        for u in act():
            if verdict[u] == "failed":
                state[u] = DEMOTED
        for u, e in base.items():
            if e.state == DEMOTED and verdict[u] == "failed" and streak[u] >= 2:
                state[u] = RETIRED
    if "re" in groups:
        for u in sorted([u for u, e in base.items() if e.state in (DEMOTED, RETIRED)], key=place):
            friends = [v for v in act() if everything[v].cls == everything[u].cls]
            if verdict[u] == "passed" and not any(
                jac(u, v) >= 0.5 or len(rows[u] & rows[v]) >= 0.95 * len(rows[u]) for v in friends
            ):
                state[u], conf[u], streak[u] = ACTIVE, low[u], 0
    if "cr" in groups:
        for u in act():
            if u in base and base[u].state == ACTIVE and len(rows[u]) >= 25:
                conf[u] = low[u]
    return {u: (state[u], conf[u], streak[u]) for u in state}


@pytest.mark.parametrize("trial", range(12))
def test_operator_equals_the_literal_version_on_random_layers(trial):
    rng = np.random.default_rng(trial)
    n = 400
    x = rng.random((n, 3)).astype(np.float32).round(2)
    y = ((x[:, 0] > 0.5) ^ (rng.random(n) < 0.02)).astype(np.int8)
    neural = np.where(rng.random(n) < 0.03, 1 - y, y).astype(np.int8)

    def random_rule():
        cut = float(rng.choice([0.45, 0.5, 0.55]))
        cls = int(rng.random() < 0.5) if rng.random() < 0.3 else None
        up = bool(rng.random() < 0.5)
        conditions = [(0, ">" if up else "<=", cut)]
        if rng.random() < 0.7:
            conditions.append((1, "<=", float(rng.choice([0.3, 0.6, 0.65, 0.9, 0.92]))))
        return Rule(int(up) if cls is None else cls, tuple(conditions))

    for _ in range(8):
        pool = list({r.text: r for r in (random_rule() for _ in range(12))}.values())
        k = len(pool) // 2
        base = {
            f"b{i}": Entry(r, str(rng.choice([ACTIVE, ACTIVE, DEMOTED, RETIRED])), 0.9, int(rng.integers(0, 2)))
            for i, r in enumerate(pool[:k])
        }
        candidates = {f"c{i}": r for i, r in enumerate(pool[k:])}
        for groups in COALITIONS:
            out = operate(base, candidates, Validation(x, y, neural), groups, 9, PRIMARY)
            got = {u: (e.state, e.confidence, e.streak) for u, e in out.base.items()}
            assert got == literal(base, candidates, x, y, neural, groups, 9, PRIMARY)
