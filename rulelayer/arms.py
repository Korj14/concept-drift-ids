"""Phase B: the rule-layer arms, replayed read-only over a recorded trajectory (protocol 4, 5.4).

What an opportunity sees (generation evidence, candidates, validation evidence) depends on its clock
only. It is therefore built once per clock and shared by all arms that open there: evidence is
identical across knockouts by construction. Arms differ in the clocks and in what they may publish.
"""
import time
from dataclasses import dataclass, field

import numpy as np

from .lifecycle import ACTIVE, Entry, Validation, operate, rebuild
from .monitors import completion, input_shift_events, lagged, scheduled, shift_statistic, triggered
from .rules import PASSED, Rule, distil, judge, screened, weigh
from .seeds import derive
from .settings import ALL_GROUPS, ATTACK, BENIGN, COALITIONS, Design, coalition_name
from .streams import Labels, Rows, Stream
from .trajectory import Trajectory

GROUPS_OF = {coalition_name(c): c for c in COALITIONS} | {a: ALL_GROUPS for a in ("M-per", "M-lag", "M-lf")}


# ------------------------------------------------------------------ fusion (5.1, 5.6)
class Covers:
    """Rows of the stream covered by each rule, computed once per rule."""

    def __init__(self, x):
        self._x, self._masks = x, {}

    def __call__(self, rule: Rule) -> np.ndarray:
        if rule.text not in self._masks:
            self._masks[rule.text] = np.packbits(rule.covers(self._x))
        return np.unpackbits(self._masks[rule.text], count=len(self._x)).view(bool)


def layer(base: dict, covers, start: int, stop: int):
    """The symbolic answer of a rule base on rows start ... stop - 1.

    Returns the class (-1: no rule, or rules of both classes), the confidence, and the index of the
    deciding rule in the returned list of names: the covering rule with the highest confidence.
    """
    n = stop - start
    names = sorted((u for u, e in base.items() if e.state == ACTIVE), key=lambda u: (-base[u].confidence, base[u].rule.text))
    first = {c: np.full(n, -1, np.int32) for c in (BENIGN, ATTACK)}
    for i in range(len(names) - 1, -1, -1):  # the most confident rule is written last
        rule = base[names[i]].rule
        first[rule.cls][covers(rule)[start:stop]] = i
    attack, benign = first[ATTACK] >= 0, first[BENIGN] >= 0
    cls = np.where(attack & ~benign, ATTACK, np.where(benign & ~attack, BENIGN, -1)).astype(np.int8)
    decider = np.where(cls == ATTACK, first[ATTACK], np.where(cls == BENIGN, first[BENIGN], -1))
    confidence = np.array([base[u].confidence for u in names] + [np.nan])[decider]
    return cls, confidence, decider, names


def fuse(p, tau: float, cls, confidence, lam: float):
    """Hybrid score and decision.

    The decision compares distances from tau, not the fused score itself with tau: rounding could
    otherwise move a score that lies exactly at tau. Agreement can so never be overturned (5.6).
    """
    p = np.asarray(p, np.float64)
    ruled = cls >= 0
    u = np.clip((np.where(ruled, confidence, 0.5) - 0.5) / 0.5, 0, 1)
    side = np.where(cls == ATTACK, (1 - tau) * u, -tau * u)  # symbolic score minus tau
    score = np.where(ruled, lam * p + (1 - lam) * (tau + side), p)
    decision = np.where(ruled, lam * (p - tau) + (1 - lam) * side >= 0, p >= tau)
    return score, decision.astype(np.int8)


# ------------------------------------------------------------------ evidence of one opportunity
@dataclass
class Opportunity:
    clock: int
    checkpoint: int  # the one that predicts row clock + 1
    leaves: int
    candidates: dict  # name: Rule
    completes: int
    validation: Validation | None  # None: the stream ended first
    detector_changed: bool  # while the validation rows were being predicted
    seconds: np.ndarray  # wall-clock and processor time


@dataclass(frozen=True)
class Version:
    """A rule base and the first row it decides."""

    start: int
    base: dict
    transaction: int  # -1: the initial layer


@dataclass
class ArmRecord:
    arm: str
    transactions: list = field(default_factory=list)
    versions: list = field(default_factory=list)
    clocks_dropped: int = 0  # M-lag: clocks beyond the stream
    seconds: dict = field(default_factory=dict)  # own work, and evidence as if no other arm had shared it

    def at(self, row: int) -> Version:
        return [v for v in self.versions if v.start <= row][-1]


def clock() -> np.ndarray:
    return np.array([time.perf_counter(), time.process_time()])


class Replay:
    """All arms of one run. It reads the trajectory and never writes to it.

    `leaves` lets several configurations of one trajectory share the rules distilled at a clock:
    these depend on the source of the rules, the clock and the generation window, on nothing else.
    """

    def __init__(self, stream: Stream, trajectory: Trajectory, d: Design, leaves: dict | None = None):
        assert (d.latency, d.detector) == (trajectory.design.latency, trajectory.design.detector)
        self._leaves = {} if leaves is None else leaves
        self.d, self.a, self.n = d, trajectory, len(stream)
        x = trajectory.pre(stream.x)
        x.setflags(write=False)
        self.x, self.rows, self.labels = x, Rows(x), Labels(stream.y, d.latency)
        self.neural = trajectory.neural
        self.neural.setflags(write=False)
        self.covers = Covers(x)
        self._stream, self._opportunities, self._r0, self._events = stream, {}, None, {}

    def _seed(self, name, clock=None):
        return derive(self.a.scenario, self.a.seed, name, clock)

    def _distil(self, key, detector, x, decided, y, seeds) -> tuple:
        """The leaves, and the time saved because another configuration had distilled them already."""
        if key in self._leaves:
            return self._leaves[key]
        began = clock()
        leaves = distil(detector, x, decided, y, seeds, self.d)
        self._leaves[key] = leaves, clock() - began
        return leaves, np.zeros(2)

    # -------------------------------------------------------------- the initial layer
    def initial(self) -> tuple:
        """R0: distilled on the training rows, admitted on the development rows (5.1)."""
        if self._r0 is None:
            began, d, s, a = clock(), self.d, self._stream, self.a
            train_x, dev_x = a.pre(s.train_x), a.pre(s.dev_x)
            source = "r0-information" if d.provenance == "P2" else "r0-attribution"
            leaves, shared = self._distil(
                (source, None, len(train_x)), a.detectors[0], train_x, a.detectors[0].decisions(train_x, a.tau),
                s.train_y, (self._seed(source), self._seed("r0-tree")),
            )  # fmt: skip
            decided = a.detectors[0].decisions(dev_x, a.tau)
            base, admission = {}, []
            for i, rule in enumerate(leaves):
                ev = weigh(rule, rule.covers(dev_x), s.dev_y, decided)
                verdict = judge(rule, ev, d)
                admission.append((rule, ev, verdict))
                if verdict == PASSED:
                    base[f"r0:{i}"] = Entry(rule, ACTIVE, ev.precision_bounds[0])
            self._r0 = base, admission, clock() - began + shared
        return self._r0

    # -------------------------------------------------------------- one opportunity
    def opportunity(self, t: int) -> Opportunity:
        if t not in self._opportunities:
            self._opportunities[t] = self._build(t)
        return self._opportunities[t]

    def _build(self, t: int) -> Opportunity:
        began, d, a = clock(), self.d, self.a
        k = min(a.checkpoint(t + 1), len(a.detectors) - 1)
        stop = self.labels.matured(t)
        start = stop - d.generation_rows
        x, y = self.rows.get(start, stop, t), self.labels.get(start, stop, t)
        decided = a.detectors[k].decisions(x, a.tau)
        source = "candidate-information" if d.provenance == "P2" else "candidate-attribution"
        seeds = self._seed(source, t), self._seed("candidate-tree", t)
        leaves, shared = self._distil((source, t, d.generation_rows), a.detectors[k], x, decided, y, seeds)
        candidates = {
            f"{t}:{i}": rule for i, rule in enumerate(leaves) if screened(rule, weigh(rule, rule.covers(x), y, decided), d)
        }
        end = completion(t, d)
        seen = None
        if end < self.n:
            first, last = t + 1, t + 1 + d.validation_rows
            seen = Validation(self.rows.get(first, last, end), self.labels.get(first, last, end), self.neural[first:last])
        changed = any(t + 1 < s <= min(t + d.validation_rows, self.n - 1) for s in a.starts)
        return Opportunity(t, k, len(leaves), candidates, end, seen, changed, clock() - began + shared)

    # -------------------------------------------------------------- clocks
    def clocks(self, arm: str) -> tuple:
        """Opened opportunities of an arm, and the clocks that fell beyond the stream."""
        d, n = self.d, self.n
        if arm in ("N", "F"):
            return [], 0
        if arm == "M-per":
            return scheduled(self.a.scenario, self.a.seed, n, d), 0
        if arm == "M-lf":
            return triggered(self.shift_events(), n, d), 0
        opened = triggered(self.a.updates, n, d)
        return lagged(opened, n, d) if arm == "M-lag" else (opened, 0)

    def shift_events(self) -> list:
        if "M-lf" not in self._events:
            pre = self.a.pre
            statistic = shift_statistic(pre(self._stream.train_x), pre(self._stream.dev_x), self.x)
            self._events["M-lf"] = input_shift_events(statistic, self.d)
        return self._events["M-lf"]

    # -------------------------------------------------------------- one arm
    def run(self, arm: str) -> ArmRecord:
        base = {} if arm == "N" else self.initial()[0]
        opened, dropped = self.clocks(arm)
        evidence = sum((self.opportunity(e.clock).seconds for e in opened), np.zeros(2))
        began = clock()
        out = ArmRecord(arm, versions=[Version(0, base, -1)], clocks_dropped=dropped)
        for event in opened:
            o = self.opportunity(event.clock)
            entry = {
                "clock": o.clock, "cause": event.cause, "completes": o.completes, "checkpoint": o.checkpoint,
                "leaves": o.leaves, "candidates": len(o.candidates), "detector_changed": o.detector_changed,
                "completed": o.validation is not None, "effects": [], "notes": [], "verdicts": {}, "evidence": {},
            }  # fmt: skip
            out.transactions.append(entry)
            if o.validation is None:
                continue
            if arm == "M-reb":
                result = rebuild(base, o.candidates, o.validation, o.completes, self.d)
            else:
                result = operate(base, o.candidates, o.validation, GROUPS_OF[arm], o.completes, self.d)
            base = result.base
            entry |= {
                "effects": result.effects, "notes": result.notes,
                "verdicts": result.verdicts, "evidence": result.evidence,
            }  # fmt: skip
            out.versions.append(Version(o.completes + 1, base, len(out.transactions) - 1))
        own = clock() - began
        out.seconds = {"wall": float(own[0]), "cpu": float(own[1]), "evidence wall": float(evidence[0]), "evidence cpu": float(evidence[1])}
        return out

    # -------------------------------------------------------------- the hybrid
    def symbolic(self, record: ArmRecord):
        """Class, confidence and version index of every stream row under the versions in force."""
        cls, confidence, version = np.full(self.n, -1, np.int8), np.full(self.n, np.nan), np.zeros(self.n, np.int32)
        for i, v in enumerate(record.versions):
            stop = record.versions[i + 1].start if i + 1 < len(record.versions) else self.n
            if v.start < stop:
                cls[v.start : stop], confidence[v.start : stop], _, _ = layer(v.base, self.covers, v.start, stop)
            version[v.start : stop] = i
        return cls, confidence, version


def replay(stream: Stream, trajectory: Trajectory, d: Design, arms) -> tuple:
    """Runs the arms and proves that the trajectory was left as it was."""
    before = trajectory.digest()
    r = Replay(stream, trajectory, d)
    records = {arm: r.run(arm) for arm in arms}
    if trajectory.digest() != before:
        raise RuntimeError("an arm changed the neural trajectory")
    return r, records
