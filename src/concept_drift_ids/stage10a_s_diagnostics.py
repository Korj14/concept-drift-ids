"""Prospective Stage 10A read-only sensitivity operators. No treatment launcher."""
from dataclasses import replace
from hashlib import sha256
from statistics import mean, median

import numpy as np

from .cd_symbolic_lifecycle import CandidateRule, OnlineRuleGate, evaluate_rule_mask
from .symbolic import Condition, activation_mask


def withdrawal_step(streak, status):
    """WD2. Abstention and a pending failure both suppress the vote."""
    if type(streak) is not int or streak < 0:
        raise ValueError("Invalid completed failure count")
    if status == "valid":
        return "active", 0
    if status == "evidence_insufficient":
        return "abstaining", streak
    if status != "quality_failed":
        raise ValueError("Unknown validation outcome")
    return ("pending", "demoted", "retired")[min(streak, 2)], streak + 1


def withdrawal_history(trajectory, gate=OnlineRuleGate()):
    """WD1 is R itself. Replay its maintenance checks for WD2 status intervals.

    Both variants suppress a vote on the first failure and restore it on
    a pass. Separate administrative persistence from actual voting changes.
    """
    events = []
    counts = {}
    for r in sorted(trajectory.final_state.revisions,
                    key=lambda x: (x.valid_from, x.valid_to is None, x.rule_revision_id)):
        key = r.semantic_rule_id
        if r.lifecycle_transition in {"retained", "reactivated"}:
            status = "valid"
        elif r.lifecycle_transition in {"demoted", "retired", "retired_failed"}:
            status = ("evidence_insufficient" if r.support < gate.min_support
                      or r.covered_count < gate.min_covered else "quality_failed")
        else:
            # Candidate additions, conflict and refinement use inherited policy.
            counts[key] = r.failure_streak
            events.append((r.valid_from, key, r.lifecycle_state, r.lifecycle_state,
                           r.failure_streak, r.valid_to))
            continue
        wd2, counts[key] = withdrawal_step(counts.get(key, 0), status)
        events.append((r.valid_from, key, r.lifecycle_state, wd2, counts[key], r.valid_to))
    return tuple(dict(start=start, end=end, semantic_id=key, wd1=wd1, wd2=wd2,
                      completed_failures=streak)
                 for start, key, wd1, wd2, streak, end in events)



def bootstrap_diagnostic(item, validation, feature_names, seed, gate=OnlineRuleGate()):
    """Replay the actual R candidate gate before varying Monte Carlo precision."""
    if (gate.bootstrap_replicates != 100 or seed not in range(5)
            or item.arm not in {"d_drift", "d_periodic"}
            or tuple(r.row_id for r in validation) != item.validation_row_ids
            or len(set(item.validation_row_ids)) != len(validation)
            or any(r.neural_checkpoint_sha256 != item.neural_checkpoint_sha256
                   for r in validation)):
        raise ValueError("Unexpected R evidence identity")
    evidence = item.lifecycle.lifecycle.candidate_evidence
    original = {e["candidate_id"]: e for e in evidence}
    candidates = item.generation_payload.get("candidates", [])
    if (len(original) != len(evidence) or len(candidates) != len(original)
            or set(original) != {x["candidate_id"] for x in candidates}):
        raise ValueError("Incomplete candidate registry")
    output = []
    for data in candidates:
        cid = data["candidate_id"]
        candidate = CandidateRule(cid, data["seed"], tuple(Condition(**v)
                                  for v in data["antecedent"]), data["consequent"],
                                  data["generation_evidence_id"])
        baseline = original[cid]
        if (candidate.seed != seed or candidate.generation_evidence_id != item.generation_evidence_id
                or candidate.semantic_rule_id != baseline["semantic_rule_id"]):
            raise ValueError("R candidate changed")
        inputs = dict(mask=activation_mask(np.stack([r.features for r in validation]),
                                           feature_names=feature_names, conditions=candidate.conditions),
                      y_true=np.array([r.true_label for r in validation]),
                      neural_decision=np.array([r.neural_decision for r in validation]),
                      consequent=candidate.consequent, complexity=len(candidate.conditions))
        check = evaluate_rule_mask(**inputs, gate=gate, bootstrap_random_state=(
            20261020 + 1000 * seed + 10 * item.opportunity_id + 3))
        if any(baseline[k] != v for k, v in check.to_dict().items()):
            raise ValueError("R gate replay mismatch")
        key = f"stage10a-s-b1000|{seed}|{item.arm}|{item.opportunity_id}|{cid}"
        rng = int.from_bytes(sha256(key.encode()).digest()[:4], "big")
        high = evaluate_rule_mask(**inputs, gate=replace(gate, bootstrap_replicates=1000),
                                  bootstrap_random_state=rng)
        delta = round(high.stability - check.stability, 3)
        flip = high.gate_pass != check.gate_pass
        output.append(dict(candidate_id=cid, rng=rng, stability_100=check.stability,
                           stability_1000=high.stability, delta=delta, flip=flip,
                           flag=flip or abs(delta) > 0.05))
    return tuple(output)


def _rate(a, b):
    return a / b if b else None


def explanation_metrics(y, symbolic, neural, fused, conflicts):
    """Evaluator-only input, already sliced. Symbolic -1 means no vote."""
    y, symbolic, neural, fused, conflicts = map(np.asarray, (y, symbolic, neural, fused, conflicts))
    if (any(x.ndim != 1 or len(x) != len(y) for x in (y, symbolic, neural, fused, conflicts))
            or any(not np.isin(x, (0, 1)).all() for x in (y, neural, fused, conflicts))
            or not np.isin(symbolic, (-1, 0, 1)).all()):
        raise ValueError("Invalid aligned evaluator records")
    conflicts = conflicts.astype(bool)
    covered = symbolic != -1
    if np.any(conflicts & covered):
        raise ValueError("Unresolved conflict cannot vote")
    out = dict(n=len(y), conflict_rate=_rate(int(conflicts.sum()), len(y)),
               uncovered_rate=_rate(int((~covered & ~conflicts).sum()), len(y)))
    for label in (0, 1):
        rows = y == label
        votes = rows & covered
        n, k = int(rows.sum()), int(votes.sum())
        correct = int((votes & (symbolic == label)).sum())
        out[label] = dict(rows=n, covered=k, coverage=_rate(k, n),
                          correct_coverage=_rate(correct, n), correct_on_covered=_rate(correct, k),
                          fidelity=_rate(int((votes & (symbolic == neural)).sum()), k))
    out.update(recall=_rate(int(((y == 1) & (fused == 1)).sum()), out[1]["rows"]),
               fnr=_rate(int(((y == 1) & (fused == 0)).sum()), out[1]["rows"]),
               fpr=_rate(int(((y == 0) & (fused == 1)).sum()), out[0]["rows"]))
    return out


def authority_metrics(trajectory, start, stop, checks):
    """Half-open evaluator interval. Include prior history to retain lineage age."""
    if not 0 <= start < stop <= 138530:
        raise ValueError("Invalid reporting interval")
    changes = [(0, trajectory.initial_state), *trajectory.publications]
    complexity, persistence, recoveries = [], {}, []
    first, demotions = {}, {}
    weighted = weight = churn = switches = 0
    previous = {}
    added = withdrawn = 0
    ages = []
    for i, (clock, state) in enumerate(changes):
        end = changes[i + 1][0] if i + 1 < len(changes) else 138530
        if end <= clock:
            raise ValueError("Unordered publication")
        if clock >= stop:
            break
        active = {r.semantic_rule_id: r for r in state.active_revisions()}
        for r in state.revisions:
            first.setdefault(r.lineage_id, r.valid_from)
            if r.valid_from == clock and r.lifecycle_state == "demoted":
                demotions.setdefault(r.lineage_id, clock)
        for r in active.values():
            if r.lineage_id in demotions:
                when = demotions.pop(r.lineage_id)
                if when >= start:
                    recoveries.append((r.lineage_id, clock - when, False))
        if clock and clock >= start:
            old_ids = {r.rule_revision_id for r in previous.values()}
            new_ids = {r.rule_revision_id for r in active.values()}
            added += len(new_ids - old_ids)
            withdrawn += len(old_ids - new_ids)
            churn += len(previous.keys() ^ active.keys())
            switches += int(clock > start and previous.keys() != active.keys())
        previous = active
        a, b = max(clock, start), min(end, stop)
        if a >= b:
            continue
        version = persistence.setdefault(state.rule_base_version_id, [0, False])
        version[0] += b - a
        version[1] = b == stop
        for r in active.values():
            age = a - first[r.lineage_id]
            if age < 0:
                raise ValueError("Negative lineage age")
            ages.append((r.lineage_id, a, b, age, age + b - a - 1))
            total_age = (b-a) * (2*age + b-a-1) // 2
            weighted += total_age * r.complexity
            weight += total_age
            complexity.append(r.complexity)
    recoveries.extend((key, stop - t, True) for key, t in demotions.items() if t >= start)
    statuses = [v for t, v in checks if start <= t < stop and v != "evidence_insufficient"]
    n = stop-start
    return dict(revision_additions=added, revision_withdrawals=withdrawn,
                revision_churn_per_10000=10000*(added+withdrawn)/n,
                age_intervals=ages, churn=churn, churn_per_10000=10000*churn/n, persistence=persistence,
                continuity=_rate(n-1-switches, n-1), recovery=recoveries,
                complexity_mean=mean(complexity) if complexity else None,
                complexity_median=median(complexity) if complexity else None,
                age_weighted_complexity=_rate(weighted, weight),
                staleness=_rate(statuses.count("quality_failed"), len(statuses)))
