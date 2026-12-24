"""The lifecycle operator and the rebuild step (protocol 3, 5.6).

An arm's rule base is a dict {uid: Entry}. The operator reads the published base and the validation
evidence, and changes the base only through `_Desk.publish`, which knows the group of every effect.
An effect without a group cannot be published, and `audit` checks afterwards that every difference
between the old and the new base is covered by a published effect.
"""
from dataclasses import dataclass, field, replace

import numpy as np

from .rules import FAILED, PASSED, UNDECIDED, Evidence, Rule, judge, weigh
from .settings import Design

ACTIVE, DEMOTED, RETIRED, DROPPED = "active", "demoted", "retired", "dropped"

# the complete mapping of section 3
GROUP_OF = {
    "new_addition": "add",
    "refined": "add",
    "refined_predecessor": "add",
    "merge_consolidation": "add",
    "merged": "add",
    "cross_class_addition": "add",
    "cross_class_demotion": "add",
    "unresolved_cross_class_conflict": "add",
    "quality_failed": "wd",
    "retired": "wd",
    "reactivated": "re",
    "confidence_refreshed": "cr",
}
REBUILT = "rebuilt"  # M-reb only; it belongs to no group


class UnmappedEffect(Exception):
    """An effect that the operator mapping does not contain, or whose group is off."""


@dataclass(frozen=True)
class Entry:
    rule: Rule
    state: str
    confidence: float
    streak: int = 0
    active_from: int = 0  # first row it decides in its current active period


@dataclass(frozen=True)
class Effect:
    kind: str
    uid: str
    other: str | None = None

    @property
    def group(self):
        return GROUP_OF.get(self.kind)


@dataclass
class Outcome:
    base: dict
    effects: list
    verdicts: dict
    evidence: dict
    notes: list = field(default_factory=list)  # withdrawal_suppressed, blocked reactivations


class Validation:
    """Cover, evidence and overlap of rules on the validation rows. Shared by all arms of a run."""

    def __init__(self, x, y, neural):
        self.x, self.y, self.neural = x, y, neural
        self._mask, self._evidence, self._both = {}, {}, {}

    def mask(self, uid: str, rule: Rule):
        if uid not in self._mask:
            self._mask[uid] = rule.covers(self.x)
        return self._mask[uid]

    def evidence(self, uid: str, rule: Rule) -> Evidence:
        if uid not in self._evidence:
            self._evidence[uid] = weigh(rule, self.mask(uid, rule), self.y, self.neural)
        return self._evidence[uid]

    def both(self, a, b) -> int:
        """Rows covered by both rules. a and b are (uid, rule)."""
        key = (a[0], b[0]) if a[0] < b[0] else (b[0], a[0])
        if key not in self._both:
            self._both[key] = int((self.mask(*a) & self.mask(*b)).sum())
        return self._both[key]

    def jaccard(self, a, b) -> float:
        both = self.both(a, b)
        either = self.evidence(*a).covered + self.evidence(*b).covered - both
        return both / either if either else 0.0


class _Desk:
    """Holds the base while the operator works, and publishes effects."""

    def __init__(self, base, groups):
        self.base, self.groups, self.effects = dict(base), frozenset(groups), []

    def on(self, group):
        return group in self.groups

    def publish(self, kind, uid, entry=None, other=None):
        if GROUP_OF.get(kind) not in self.groups:
            raise UnmappedEffect(f"{kind}: group {GROUP_OF.get(kind)} is not switched on")
        if entry is not None:
            self.base[uid] = entry
        self.effects.append(Effect(kind, uid, other))


def operate(base: dict, candidates: dict, seen: Validation, groups, now: int, d: Design) -> Outcome:
    """One completed validation. `candidates` is {uid: Rule}; new rules decide from row now + 1."""
    known = {u: e.rule for u, e in base.items()} | dict(candidates)
    assert len(known) == len(base) + len(candidates), "a candidate carries the name of a known rule"
    ev = {u: seen.evidence(u, r) for u, r in known.items()}
    verdict = {u: judge(r, ev[u], d) for u, r in known.items()}
    if d.accept_all:
        verdict.update({u: PASSED for u in candidates})
    low = {u: ev[u].precision_bounds[0] for u in known}
    order = lambda u: (-low[u], -ev[u].covered, known[u].text, u)  # 5.6, step 1
    overlap = lambda a, b: seen.jaccard((a, known[a]), (b, known[b]))
    inside = lambda a, b: seen.both((a, known[a]), (b, known[b])) / ev[a].covered if ev[a].covered else 0.0
    confidence = lambda u: low[u] if ev[u].covered else 0.5

    desk = _Desk(base, groups)
    notes = []
    was_out = {u for u, e in base.items() if e.state in (DEMOTED, RETIRED)}
    was_demoted = {u for u, e in base.items() if e.state == DEMOTED}
    for u, e in base.items():  # failure streaks
        if verdict[u] == PASSED and e.streak:
            desk.base[u] = replace(e, streak=0)
        elif verdict[u] == FAILED and desk.on("wd"):
            desk.base[u] = replace(e, streak=e.streak + 1)
    state = lambda u: desk.base[u].state
    active = lambda: sorted((u for u, e in desk.base.items() if e.state == ACTIVE), key=order)
    fresh = lambda u: Entry(known[u], ACTIVE, confidence(u), 0, now + 1)
    out = lambda u: replace(desk.base[u], state=DEMOTED)

    if desk.on("add"):
        # step 1: candidates
        for c in sorted((c for c in candidates if verdict[c] == PASSED), key=order):
            mates = [(overlap(c, u), u) for u in active() if known[u].cls == known[c].cls]
            rivals = [(overlap(c, u), u) for u in active() if known[u].cls != known[c].cls and verdict[u] == FAILED]
            first = lambda found: min(found, key=lambda f: (-f[0], order(f[1])))[1]
            same = [m for m in mates if m[0] >= d.same_rule]
            related = [m for m in mates if d.related_rule <= m[0] < d.same_rule]
            beaten = [m for m in rivals if m[0] >= d.related_rule]
            if same or related:
                u = first(same or related)
                replaces = verdict[u] == FAILED or d.accept_all or (not same and low[c] > low[u])
                if replaces:
                    desk.publish("refined", c, fresh(c), u)
                    desk.publish("refined_predecessor", u, out(u), c)
            elif beaten:
                u = first(beaten)
                desk.publish("cross_class_addition", c, fresh(c), u)
                desk.publish("cross_class_demotion", u, out(u), c)
            else:
                desk.publish("new_addition", c, fresh(c))
        # step 2: existing pairs, each once, in the order of step 1
        rules = active()
        for i, a in enumerate(rules):
            for b in rules[i + 1 :]:
                if state(a) != ACTIVE or state(b) != ACTIVE:
                    continue
                if known[a].cls == known[b].cls:
                    small, large = (a, b) if ev[a].covered < ev[b].covered else (b, a)  # b comes later
                    if verdict[a] == verdict[b] == PASSED and inside(small, large) >= d.contained:
                        desk.publish("merge_consolidation", large, None, small)
                        desk.publish("merged", small, out(small), large)
                elif {verdict[a], verdict[b]} == {PASSED, FAILED} and overlap(a, b) >= d.related_rule:
                    loser, winner = (a, b) if verdict[a] == FAILED else (b, a)
                    desk.publish("cross_class_demotion", loser, out(loser), winner)

    # step 3: withdrawal
    for u in active():
        if verdict[u] == FAILED:
            if desk.on("wd"):
                desk.publish("quality_failed", u, out(u))
            else:
                notes.append(("withdrawal_suppressed", u))
    if desk.on("wd"):
        for u in sorted(was_demoted, key=order):
            if verdict[u] == FAILED and desk.base[u].streak >= d.retire_after:
                desk.publish("retired", u, replace(desk.base[u], state=RETIRED))

    # step 4: reactivation
    if desk.on("re"):
        for u in sorted((u for u in was_out if verdict[u] == PASSED), key=order):
            mates = [v for v in active() if known[v].cls == known[u].cls]
            if any(overlap(u, v) >= d.related_rule or inside(u, v) >= d.contained for v in mates):
                notes.append(("reactivation_blocked", u))
            else:
                desk.publish("reactivated", u, fresh(u))

    # step 5: confidence of retained rules
    if desk.on("cr"):
        for u in active():
            retained = u in base and base[u].state == ACTIVE
            if retained and ev[u].covered >= d.min_cover and low[u] != desk.base[u].confidence:
                desk.publish("confidence_refreshed", u, replace(desk.base[u], confidence=low[u]))

    # rows on which active rules of both classes meet: the layer abstains there, whatever is on;
    # the record of it belongs to addition
    rules = active() if desk.on("add") else []
    for i, a in enumerate(rules):
        for b in rules[i + 1 :]:
            if known[a].cls != known[b].cls and seen.both((a, known[a]), (b, known[b])):
                desk.publish("unresolved_cross_class_conflict", a, None, b)

    audit(base, desk.base, desk.effects, desk.groups)
    return Outcome(desk.base, desk.effects, verdict, ev, notes)


def rebuild(base: dict, candidates: dict, seen: Validation, now: int, d: Design) -> Outcome:
    """M-reb: the whole active layer out, every candidate that passed in, as one step (4)."""
    known = {u: e.rule for u, e in base.items() if e.state == ACTIVE} | dict(candidates)
    ev = {u: seen.evidence(u, r) for u, r in known.items()}
    verdict = {u: judge(r, ev[u], d) for u, r in known.items()}
    new = {u: replace(e, state=DROPPED) if e.state == ACTIVE else e for u, e in base.items()}
    for c, rule in candidates.items():
        if verdict[c] == PASSED:
            new[c] = Entry(rule, ACTIVE, ev[c].precision_bounds[0], 0, now + 1)
    audit(base, new, [Effect(REBUILT, "layer")], frozenset())
    return Outcome(new, [Effect(REBUILT, "layer")], verdict, ev)


_EXPLAINS = {  # which published effects explain which change of an entry
    "appeared": {"new_addition", "refined", "cross_class_addition"},
    (ACTIVE, DEMOTED): {"refined_predecessor", "merged", "cross_class_demotion", "quality_failed"},
    (DEMOTED, RETIRED): {"retired"},
    (DEMOTED, ACTIVE): {"reactivated"},
    (RETIRED, ACTIVE): {"reactivated"},
}


def audit(old: dict, new: dict, effects, groups):
    """Every difference between two rule bases must be covered by a published effect of a group that is on."""
    kinds = {}
    for e in effects:
        if e.kind != REBUILT and GROUP_OF.get(e.kind) not in groups:
            raise UnmappedEffect(e.kind)
        kinds.setdefault(e.uid, set()).add(e.kind)
    if any(e.kind == REBUILT for e in effects):
        if len(effects) != 1 or groups:
            raise UnmappedEffect("a rebuild publishes one effect and no other")
        return
    for u in old.keys() | new.keys():
        got = kinds.get(u, set())
        if u not in new:
            raise UnmappedEffect(f"{u} disappeared")
        if u not in old:
            if not got & _EXPLAINS["appeared"]:
                raise UnmappedEffect(f"{u} appeared without an effect")
            continue
        a, b = old[u], new[u]
        if a.state != b.state and not got & _EXPLAINS.get((a.state, b.state), set()):
            raise UnmappedEffect(f"{u}: {a.state} to {b.state} without an effect")
        if a.confidence != b.confidence and not got & {"confidence_refreshed", "reactivated"}:
            raise UnmappedEffect(f"{u}: confidence changed without an effect")
        if b.streak > a.streak and "wd" not in groups:
            raise UnmappedEffect(f"{u}: failure streak advanced without withdrawal")
        if a.rule != b.rule:
            raise UnmappedEffect(f"{u}: the rule itself changed")
