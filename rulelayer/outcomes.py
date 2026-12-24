"""Outcomes of one run (protocol 7). Evaluator only: this is the first place that knows the boundary.

Everything is a plain dict, ready for a file. None stands for "not available", and every such case
is counted. Lists called `windows` have one entry per window, in order.
"""
import numpy as np

from .arms import ArmRecord, Replay, fuse, layer
from .detector import choose_threshold, mcc, probability
from .lifecycle import ACTIVE, GROUP_OF, REBUILT
from .rules import wilson
from .settings import ATTACK, BENIGN, Design
from .streams import Stream, Truth

STATES = ("valid-faithful", "valid-unfaithful", "invalid-faithful", "invalid-unfaithful", "indeterminate", "NA")
ABSENT = "not active"
DETECTION = ("mcc", "ap", "precision", "recall", "f1", "fpr")
EXPLANATION = ("coverage", "changed", "mcsc", "csc_benign", "csc_attack")
TIMES = ("Duration", "IAT", "/s", "Active", "Idle")  # in the names of the features that measure time


def windows_of(boundary: int, n: int, size: int) -> list:
    """(start, stop, region). No window crosses the boundary; the last of a region may be shorter."""
    out = []
    for region, a, b in (("pre", 0, boundary), ("post", boundary, n)):
        out += [(s, min(s + size, b), region) for s in range(a, b, size)]
    return out


def repeated_rows(stream: Stream) -> np.ndarray:
    """Stream rows that equal some training row in every feature that does not measure time (8.3).
    On such rows, detection can be mere recognition."""
    kept = [j for j, name in enumerate(stream.features) if not any(t in str(name) for t in TIMES)]
    rows = lambda x: np.ascontiguousarray(x[:, kept] + 0.0).view(np.dtype((np.void, 8 * len(kept)))).ravel()  # + 0.0: no -0
    return np.isin(rows(np.asarray(stream.x, np.float64)), np.unique(rows(np.asarray(stream.train_x, np.float64))))


# ------------------------------------------------------------------ detection and coverage
def scores(y, decision, score, cls=None, neural=None) -> dict:
    from sklearn.metrics import average_precision_score

    y, decision = np.asarray(y), np.asarray(decision)
    tp, fp = int((decision[y == 1] == 1).sum()), int((decision[y == 0] == 1).sum())
    p, n = int((y == 1).sum()), int((y == 0).sum())
    both = p > 0 and n > 0
    out = {k: None for k in DETECTION + EXPLANATION} | {"rows": len(y), "attacks": p}
    if both:
        precision, recall = tp / (tp + fp) if tp + fp else 0.0, tp / p
        out |= {
            "mcc": float(mcc(tp, fp, p - tp, n - fp)),
            "ap": float(average_precision_score(y, score)),
            "precision": precision,
            "recall": recall,
            "f1": 2 * precision * recall / (precision + recall) if tp else 0.0,
            "fpr": fp / n,
        }
    if cls is not None and len(y):
        right = cls == y  # -1, no symbolic answer, is never right
        out |= {"coverage": float((cls >= 0).mean()), "changed": float((decision != neural).mean())}
        out["csc_benign"] = float(right[y == 0].mean()) if n else None
        out["csc_attack"] = float(right[y == 1].mean()) if p else None
        out["mcsc"] = (out["csc_benign"] + out["csc_attack"]) / 2 if both else None
    return out


def mcc_at(share, recall, fpr):
    """MCC of these error rates if the attacks had this share of the rows."""
    if recall is None or fpr is None:
        return None
    return float(mcc(share * recall, (1 - share) * fpr, share * (1 - recall), (1 - share) * (1 - fpr)))


def weighted(pairs) -> dict:
    """Row-weighted mean of (rows, value); values that are not available are left out and counted."""
    pairs = list(pairs)
    known = [(n, v) for n, v in pairs if v is not None]
    rows = sum(n for n, _ in known)
    return {"mean": sum(n * v for n, v in known) / rows if rows else None, "missing": len(pairs) - len(known)}


def _share(part, whole):
    return part / whole if whole else None


# ------------------------------------------------------------------ states of a rule (7, RQ1)
def rule_axes(n: int, correct: int, agreeing: int, bar: float, d: Design) -> tuple:
    """(valid, invalid, indeterminate or NA; faithful, unfaithful, indeterminate or NA). Each is judged
    by itself: a rule known to be invalid is invalid whether or not its fidelity can be told."""
    if n < d.min_cover:
        return "NA", "NA"
    low, high = wilson([correct, agreeing], n)
    return tuple(
        names[0] if low[k] >= level else names[1] if high[k] < level else "indeterminate"
        for k, level, names in ((0, bar, ("valid", "invalid")), (1, d.bar_fidelity, ("faithful", "unfaithful")))
    )


def state_name(axes: tuple) -> str:
    """One of STATES: the four determinate ones need both axes."""
    return next((x for x in ("NA", "indeterminate") if x in axes), "-".join(axes))


def rule_state(n: int, correct: int, agreeing: int, bar: float, d: Design) -> str:
    return state_name(rule_axes(n, correct, agreeing, bar, d))


def _spells(record: ArmRecord, n: int) -> list:
    """Active periods of every rule: first row, first row after the end (None: active to the end),
    clock of the publication that ended it, and why."""
    open_, done = {}, []
    for v in record.versions:
        active = {u for u, e in v.base.items() if e.state == ACTIVE}
        transaction = record.transactions[v.transaction] if v.transaction >= 0 else None
        for u in [u for u in open_ if u not in active]:
            spell = open_.pop(u)
            done.append(spell | {"stop": v.start, "withdrawn_at": v.start - 1, "reason": _reason(u, transaction)})
        for u in active - open_.keys():
            open_[u] = {"rule": u, "cls": v.base[u].rule.cls, "start": v.start, "stop": None, "withdrawn_at": None, "reason": None}
    return sorted(done + list(open_.values()), key=lambda s: (s["start"], s["rule"]))


def _reason(uid: str, transaction: dict) -> str:
    effects = transaction["effects"]
    if any(e.kind == REBUILT for e in effects):
        return "renewed" if uid in transaction["renewed"] else "rebuild"
    kind, other = next((e.kind, e.other) for e in effects if e.uid == uid and e.kind in (
        "quality_failed", "refined_predecessor", "merged", "cross_class_demotion"))  # fmt: skip
    if kind == "cross_class_demotion":
        # the candidate took the place of this very rule (step 1), not of another one it also beat (step 2)
        paired = any(e.kind == "cross_class_addition" and e.uid == other and e.other == uid for e in effects)
        return "atomic replacement" if paired else "cross-class demotion"
    return {"quality_failed": "quality failure", "refined_predecessor": "atomic replacement", "merged": "merge"}[kind]


def mark_renewed(r: Replay, record: ArmRecord):
    """For M-reb: dropped rules that have a twin (same class, J >= 0.95) in the new layer."""
    for v, old in zip(record.versions[1:], record.versions):
        transaction = record.transactions[v.transaction]
        seen = r.opportunity(transaction["clock"]).validation
        new = [(u, e.rule) for u, e in v.base.items() if e.state == ACTIVE]
        gone = [(u, e.rule) for u, e in old.base.items() if e.state == ACTIVE]
        transaction["renewed"] = [
            g[0] for g in gone if any(g[1].cls == m[1].cls and seen.jaccard(g, m) >= r.d.same_rule for m in new)
        ]


def staleness(r: Replay, record: ArmRecord, truth: Truth, windows, decision) -> dict:
    d, y, neural, n = r.d, truth.y, r.neural, r.n
    if any(t["completed"] and any(e.kind == REBUILT for e in t["effects"]) for t in record.transactions):
        mark_renewed(r, record)
    table, kept = [], []  # one entry per window: {rule: (validity, fidelity)}, {rule: class and counts}
    decided_by = _deciders(r, record)
    occupancy = {g: dict.fromkeys(STATES, 0) for g in ("pre", "post")}
    validity = {g: dict.fromkeys(("valid", "invalid", "indeterminate", "NA"), 0) for g in ("pre", "post")}
    invalid_rows, ruled_rows = {"pre": 0, "post": 0}, {"pre": 0, "post": 0}
    moderator = {}
    for w, (a, b, region) in enumerate(windows):
        evidence = {}
        for i, v in enumerate(record.versions):
            stop = record.versions[i + 1].start if i + 1 < len(record.versions) else n
            lo, hi = max(a, v.start), min(b, stop)
            if lo >= hi:
                continue
            for u, e in v.base.items():
                if e.state == ACTIVE:
                    m = r.covers(e.rule)[lo:hi]
                    got = evidence.setdefault(u, [0, 0, 0, e.rule.cls])
                    got[0] += int(m.sum())
                    got[1] += int((y[lo:hi][m] == e.rule.cls).sum())
                    got[2] += int((neural[lo:hi][m] == e.rule.cls).sum())
        states = {u: rule_axes(k, c, f, d.bar(cls), d) for u, (k, c, f, cls) in evidence.items()}
        names, index = decided_by
        rows = index[a:b]
        for i in np.unique(rows[rows >= 0]):
            u, mine = names[i], np.flatnonzero(rows == i) + a
            ruled_rows[region] += len(mine)
            invalid_rows[region] += len(mine) * (states[u][0] == "invalid")
            if region == "post" and w > 0:
                before = state_name(table[w - 1][u]) if u in table[w - 1] else ABSENT
                gain = (decision[mine] == y[mine]).astype(int) - (neural[mine] == y[mine]).astype(int)
                for c, label in ((BENIGN, "benign"), (ATTACK, "attack")):
                    cell = moderator.setdefault(before, {}).setdefault(label, {"rows": 0, "net": 0})
                    cell["rows"] += int((y[mine] == c).sum())
                    cell["net"] += int(gain[y[mine] == c].sum())
        for s in states.values():
            occupancy[region][state_name(s)] += 1
            validity[region][s[0]] += 1
        table.append(states)
        kept.append({u: [cls, k, c, f] for u, (k, c, f, cls) in evidence.items()})

    spells = _spells(record, n)
    ends = [b for _, b, _ in windows]
    for s in spells:
        last = s["stop"] if s["stop"] is not None else n
        s["first_invalid"] = next(
            (b - 1 + d.latency for (a, b, _), states in zip(windows, table)
             if b > s["start"] and a < last and s["rule"] in states and states[s["rule"]][0] == "invalid"), None,
        )  # fmt: skip
        s["invalid_known"] = s["first_invalid"] is not None and s["first_invalid"] < n
        before = np.searchsorted(ends, s["withdrawn_at"] + 1, "right") - 1 if s["withdrawn_at"] is not None else -1
        axes = table[before].get(s["rule"]) if before >= 0 else None
        s["state_before_withdrawal"] = None if before < 0 else state_name(axes) if axes else ABSENT
        s["valid_before_withdrawal"] = bool(axes and axes[0] == "valid")
    return {
        "occupancy": occupancy,  # counts of rules times windows; below, the shares (none without active rules)
        "occupancy_share": {g: {s: _share(k, sum(c.values())) for s, k in c.items()} for g, c in occupancy.items()},
        "validity": validity,
        "evidence": kept,  # per window and rule: class, rows covered, correct, agreeing (V and F follow from these)
        "invalid_share": {g: _share(invalid_rows[g], ruled_rows[g]) for g in ruled_rows},
        "moderator": moderator,
        "spells": spells,
    }


def _deciders(r: Replay, record: ArmRecord):
    """For every row the rule that decided it, as an index into a list of names; -1 for none."""
    names, index = [], np.full(r.n, -1, np.int32)
    for i, v in enumerate(record.versions):
        stop = record.versions[i + 1].start if i + 1 < len(record.versions) else r.n
        if v.start < stop:
            _, _, decider, local = layer(v.base, r.covers, v.start, stop)
            index[v.start : stop] = np.where(decider >= 0, decider + len(names), -1)
            names += local
    return names, index


# ------------------------------------------------------------------ stability of the rule layer
def consistency(r: Replay, record: ArmRecord, windows) -> list:
    """Per window (from the second): agreement of the layers in force at the last row of this
    window and of the one before, on this window's rows. None if they never both answer."""
    out = [None]
    for (_, b0, _), (a, b, _) in zip(windows, windows[1:]):
        old, new = (layer(record.at(end - 1).base, r.covers, a, b)[0] for end in (b0, b))
        both = (old >= 0) & (new >= 0)
        out.append(float((old[both] == new[both]).mean()) if both.any() else None)
    return out


def publication_effects(r: Replay, record: ArmRecord, truth: Truth, lam: float) -> list:
    """Churn and compatibility of every completed transaction (7)."""
    out = []
    p = probability(r.a.logit)
    for old, new in zip(record.versions, record.versions[1:]):
        a, b = new.start, min(new.start + r.d.window, r.n)
        entry = {"transaction": new.transaction, "churn": None, "compatibility": None}
        if a < b:
            first, second = (
                fuse(p[a:b], r.a.tau, *layer(v.base, r.covers, a, b)[:2], lam)[1] for v in (old, new)
            )
            entry["churn"] = float((first != second).mean())
            right = first == truth.y[a:b]
            entry["compatibility"] = float((second[right] == truth.y[a:b][right]).mean()) if right.any() else None
        out.append(entry)
    return out


# ------------------------------------------------------------------ everything of one arm
def evaluate(r: Replay, record: ArmRecord, truth: Truth, lam: float | None = None) -> dict:
    lam = r.d.lam if lam is None else lam
    boundary, y = truth.boundary, truth.y
    p = probability(r.a.logit)
    cls, confidence, version = r.symbolic(record)
    score, decision = fuse(p, r.a.tau, cls, confidence, lam)
    part = lambda a, b: scores(y[a:b], decision[a:b], score[a:b], cls[a:b], r.neural[a:b])
    windows = windows_of(boundary, r.n, r.d.window)
    per_window = [part(a, b) for a, b, _ in windows]
    steady = consistency(r, record, windows)
    regions = {}
    for region, a, b in (("pre", 0, boundary), ("post", boundary, r.n)):
        mine = [i for i, w in enumerate(windows) if w[2] == region]
        regions[region] = part(a, b) | {
            "window_means": {
                k: weighted((per_window[i]["rows"], per_window[i][k]) for i in mine)
                for k in DETECTION + EXPLANATION
            },
            "temporal_consistency": weighted((per_window[i]["rows"], steady[i]) for i in mine),
        }
        if truth.repeated is not None:  # the rows that are unlike every training row (8.3)
            new = np.flatnonzero(~truth.repeated[a:b]) + a
            some = scores(y[new], decision[new], score[new], cls[new], r.neural[new])
            # leaving out rows changes the share of attacks, and MCC with it: each class gets its share in the region back
            regions[region]["new rows"] = some | {"mcc at the region's share": mcc_at(float(y[a:b].mean()), some["recall"], some["fpr"])}
    published = publication_effects(r, record, truth, lam)
    empty = np.array([not any(e.state == ACTIVE for e in v.base.values()) for v in record.versions])
    return {
        "lambda": lam,
        "regions": regions,
        "windows": [
            {"start": a, "stop": b, "region": g, "short": b - a < r.d.window, "consistency": s} | w
            for (a, b, g), w, s in zip(windows, per_window, steady)
        ],
        "staleness": staleness(r, record, truth, windows, decision),
        "publications": published,
        "churn": weighted((1, e["churn"]) for e in published),
        "compatibility": weighted((1, e["compatibility"]) for e in published),
        "empty_layer": {"pre": float(empty[version[:boundary]].mean()), "post": float(empty[version[boundary:]].mean())},
        "lifecycle": lifecycle(record, boundary),
        "seconds": record.seconds,
    }


def lifecycle(record: ArmRecord, boundary: int) -> dict:
    transactions, kinds = [], {}
    for t in record.transactions:
        for e in t["effects"]:
            kinds[e.kind] = kinds.get(e.kind, 0) + 1
        counts = {}
        for v in t["verdicts"].values():
            counts[v] = counts.get(v, 0) + 1
        transactions.append(
            {k: t[k] for k in ("clock", "cause", "completes", "completed", "detector_changed", "leaves", "candidates", "checkpoint")}
            | {
                "after_boundary": t["clock"] - boundary,
                "effects": [[e.kind, GROUP_OF.get(e.kind), e.uid, e.other] for e in t["effects"]],
                "notes": [list(n) for n in t["notes"]],
                "verdicts": counts,
                "evaluated": len(t["verdicts"]),
            }
        )
    done = [t for t in transactions if t["completed"]]
    return {
        "transactions": transactions,
        "opened": len(transactions),
        "completed": len(done),
        "censored": len(transactions) - len(done),
        "published_nothing": sum(not t["effects"] for t in done),
        "opened_in_post_and_completed": sum(t["clock"] >= boundary for t in done),
        "detector_changed_during": sum(bool(t["detector_changed"]) for t in done),
        "rules_distilled": sum(t["leaves"] for t in transactions),
        "candidates_evaluated": sum(t["candidates"] for t in done),
        "rules_evaluated": sum(t["evaluated"] for t in done),
        "published_empty": sum(not any(e.state == ACTIVE for e in v.base.values()) for v in record.versions[1:]),
        "clocks_dropped": record.clocks_dropped,
        "effects": kinds,
        "versions": len(record.versions),
        "active_rules": [sum(e.state == ACTIVE for e in v.base.values()) for v in record.versions],
    }


# ------------------------------------------------------------------ whole-run extras
def reselected(r: Replay, records: dict, truth: Truth, dev_x, dev_y, lams=(0.5, 0.7, 0.9)) -> dict:
    """Sensitivity (5.1): for each lambda the cut on the hybrid score is chosen again, on the
    development rows with the initial rules. The symbolic score itself stays tied to tau."""
    from .arms import Covers

    covers, base = Covers(dev_x), r.initial()[0]
    dev_p, p, b = probability(r.a.dev_logit), probability(r.a.logit), truth.boundary
    out = {}
    for lam in lams:
        hybrid = fuse(dev_p, r.a.tau, *layer(base, covers, 0, len(dev_x))[:2], lam)[0]
        cut = choose_threshold(hybrid, dev_y)
        row = {"threshold": cut}
        for arm, record in records.items():
            cls, confidence, _ = r.symbolic(record)
            hit = (fuse(p, r.a.tau, cls, confidence, lam)[0] >= cut).astype(np.int8)
            row[arm] = {
                g: scores(truth.y[s], hit[s], p[s])["mcc"] for g, s in (("pre", slice(0, b)), ("post", slice(b, None)))
            }
        out[str(lam)] = row
    return out


def detector_log(r: Replay, truth: Truth) -> dict:
    """The detector's own events, relative to the boundary, and the initial rule layer."""
    a = r.a
    base, admission, seconds = r.initial()
    return {
        "tau": a.tau,
        "development_mcc": a.log.get("development_mcc"),
        "updates": [{"clock": u.clock, "cause": u.cause, "after_boundary": u.clock - truth.boundary} for u in a.updates],
        "unused_detections": a.log.get("unused_detections"),
        "input_monitor": [  # M-lf: every signal of the monitor that uses no labels, whether or not it opened anything
            {"clock": e.clock, "cause": e.cause, "after_boundary": e.clock - truth.boundary} for e in r._events.get("M-lf", [])
        ],
        "training": a.log.get("training"),
        "seconds": dict(a.log.get("seconds", {}), initial_rules=float(seconds[0]), **{"initial_rules cpu": float(seconds[1])}),
        "initial_rules": [
            {
                "rule": rule.describe(r._stream.features, a.pre.original), "covered": ev.covered,
                "correct": ev.correct, "agreeing": ev.agreeing, "verdict": verdict,
            }
            for rule, ev, verdict in admission
        ],
        "admitted": len(base),
    }  # fmt: skip
