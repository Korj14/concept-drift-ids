"""Evaluator-only supplementary reporting. No model, file or launch access."""
from dataclasses import asdict
from hashlib import sha256
from io import BytesIO
from math import isfinite
from time import perf_counter
from statistics import mean, median

import numpy as np

from .cd_control_plane import SYSTEM_A_MONITOR_THRESHOLDS, canonical_sha256
from .cd_evidence import records_sha256
from .cd_symbolic_runner import SymbolicArmTrajectory
from .cd_symbolic_evaluation import (
    evaluate_dynamic_symbolic_trajectory,
    PRIMARY_NEURAL_WEIGHT, fused_threshold, macro_correct_symbolic_coverage,
)
from .cd_symbolic_lifecycle import verify_lifecycle_state
from .neural import binary_metrics
from .frozen_preprocessing import load_frozen_preprocessing
from .stage10a_s_diagnostics import authority_metrics, explanation_metrics
from .symbolic import fuse_scores

ROWS = 138530
BOUNDARY = 69260


def arm_digest(arm):
    """Pin all Phase-B revisions, publication clocks and opportunity records."""
    for state in (arm.initial_state, *(s for _, s in arm.publications), arm.final_state):
        verify_lifecycle_state(state)
    last = arm.publications[-1][1] if arm.publications else arm.initial_state
    # R can advance inactive maintenance history without changing the
    # inference version. Its compact publication list omits those entries.
    if (last.canonical_sha256 != arm.final_state.canonical_sha256
            or not isinstance(arm, SymbolicArmTrajectory) and last != arm.final_state):
        raise ValueError("Unpublished terminal S state")
    return canonical_sha256(asdict(arm))


def _opportunities(arm):
    rows = arm.opportunities
    if (len(rows) > 4 or [x.opportunity_id for x in rows] != list(range(1, len(rows)+1))
            or any(x.source_arm != arm.source_arm for x in rows)
            or arm.source_arm == "d_periodic" and len(rows) != 4):
        raise ValueError("Incomplete opportunity accounting")
    checks, detail = [], []
    for row in rows:
        if row.staleness_checks and row.validation_completion_clock is None:
            raise ValueError("Staleness check without validation")
        checks.extend((row.validation_completion_clock, status) for status in row.staleness_checks)
        detail.append(dict(slot=row.opportunity_id, clock=row.opportunity_clock, status=row.status,
                           generation_rows=len(row.generation_row_ids),
                           validation_rows=len(row.validation_row_ids),
                           confirmation_rows=len(row.confirmation_row_ids),
                           maintenance_at=row.maintenance_effective_index,
                           published_at=row.publication_effective_index,
                           shap_seconds=row.shap_seconds, surrogate_seconds=row.surrogate_seconds,
                           lifecycle_seconds=row.lifecycle_seconds))
    cf = arm.variant in {"S-CF-D", "S-CF-P"}
    counts = dict(scheduled=len(rows), attempted=sum(bool(x.generation_evidence_id) for x in rows),
                  selected=sum(bool(x.validated_candidate_ids) for x in rows) if cf else None,
                  confirmed=sum(bool(x.independently_confirmed_candidate_ids) for x in rows) if cf else None,
                  published=sum(x.publication_effective_index is not None for x in rows),
                  censored=sum("censored" in x.status for x in rows),
                  skipped_pending=sum(x.status == "pending_confirmation_skip" for x in rows))
    return checks, dict(counts=counts, slots=detail)


def _window(arm, y, evaluation, checks, start, stop):
    part = slice(start, stop)
    targets = y[part]
    symbolic = {key: getattr(evaluation, key)[part] for key in
                ("symbolic_class", "covered", "uncovered", "conflict_abstain")}
    neural = evaluation.neural_probability[part]
    threshold = fused_threshold(seed=arm.seed, neural_weight=PRIMARY_NEURAL_WEIGHT)
    detail = explanation_metrics(targets, symbolic["symbolic_class"],
                                 neural >= SYSTEM_A_MONITOR_THRESHOLDS[arm.seed],
                                 evaluation.thresholded_decision[part], symbolic["conflict_abstain"])
    both = all(detail[i]["rows"] for i in (0, 1))
    return dict(mcc=binary_metrics(targets, evaluation.fused_probability[part], threshold)["mcc"]
                if both else None,
                mcsc=macro_correct_symbolic_coverage(targets, symbolic)["mcsc"] if both else None,
                explanation={str(k): v for k, v in detail.items()}, authority=authority_metrics(arm, start, stop, checks))


def supplementary_report(arm, evaluation, targets, *, sealed_arm_sha256, snapshot_sha256,
                         shared_probabilities):
    """Only for already unblinded evaluator data supplied by a separate controller."""
    if (arm.shared_identity_sha256 != snapshot_sha256 or arm_digest(arm) != sealed_arm_sha256
            or arm.seed not in range(5) or arm.source_arm not in {"d_drift", "d_periodic"}
            or arm.variant not in {"S-H5", "S-CF-D" if arm.source_arm == "d_drift" else "S-CF-P"}):
        raise ValueError("Wrong supplementary arm or shared identity")
    y = np.asarray(targets)
    arrays = [y, evaluation.neural_probability, evaluation.symbolic_attack_probability,
              evaluation.symbolic_class, evaluation.covered, evaluation.conflict_abstain,
              evaluation.uncovered, evaluation.thresholded_decision, evaluation.fused_probability]
    if (any(a.shape != (ROWS,) for a in arrays) or not np.isin(y, (0, 1)).all()
            or not np.array_equal(evaluation.neural_probability, shared_probabilities)
            or not np.array_equal(evaluation.covered, evaluation.symbolic_class != -1)
            or not np.array_equal(evaluation.uncovered, ~(evaluation.covered | evaluation.conflict_abstain))):
        raise ValueError("Unmatched or invalid evaluator arrays")
    scores = evaluation.neural_probability
    if not np.all((scores >= 0) & (scores <= 1)):
        raise ValueError("Invalid neural scores")
    fused = fuse_scores(scores, {"covered": evaluation.covered,
                                "p_rule_attack": evaluation.symbolic_attack_probability},
                        neural_weight=PRIMARY_NEURAL_WEIGHT)
    threshold = fused_threshold(seed=arm.seed, neural_weight=PRIMARY_NEURAL_WEIGHT)
    if (not np.all((fused >= 0) & (fused <= 1))
            or not np.array_equal(fused, evaluation.fused_probability)
            or not np.array_equal(fused >= threshold, evaluation.thresholded_decision)):
        raise ValueError("Fusion or threshold mismatch")
    checks, opportunities = _opportunities(arm)
    return dict(seed=arm.seed, arm=arm.source_arm, variant=arm.variant, status="valid",
                snapshot_sha256=snapshot_sha256, arm_sha256=sealed_arm_sha256,
                opportunities=opportunities,
                windows={name: _window(arm, y, evaluation, checks, a, b)
                         for name, a, b in (("full", 0, ROWS), ("pre", 0, BOUNDARY),
                                            ("post", BOUNDARY, ROWS))})


def evaluate_sealed_arm(arm, *, arm_sha256, snapshot, snapshot_sha256, binding,
                        predictions, feature_bytes, target_bytes, feature_names):
    """Phase C only. Independent controller pins must predate evaluator access.

    No paths or model resolver are accepted. Recompute the symbolic output
    from the pinned arm itself so a different arm cannot supply its votes.
    """
    if (snapshot_sha256 != snapshot["snapshot_sha256"]
            or canonical_sha256({k: v for k, v in snapshot.items() if k != "snapshot_sha256"})
            != snapshot_sha256 or canonical_sha256(binding) != snapshot["binding_sha256"]
            or binding["seed"] != arm.seed or arm.seed != snapshot["seed"]
            or arm.shared_identity_sha256 != snapshot_sha256 or arm_digest(arm) != arm_sha256
            or records_sha256(predictions) != snapshot["streams"]["predictions"]
            or len(predictions) != ROWS or sha256(feature_bytes).hexdigest() != binding["observations_sha256"]
            or sha256(target_bytes).hexdigest() != binding["private_labels_sha256"]):
        raise ValueError("Evaluator source or trajectory substitution")
    X = np.load(BytesIO(feature_bytes), allow_pickle=False)
    y = np.load(BytesIO(target_bytes), allow_pickle=False)
    if (X.shape != (ROWS, 77) or X.dtype != np.float32 or not np.isfinite(X).all()
            or y.shape != (ROWS,) or y.dtype != np.uint8 or not np.isin(y, (0, 1)).all()
            or tuple(feature_names) != tuple(load_frozen_preprocessing().feature_columns)):
        raise ValueError("Invalid evaluator material")
    scores = np.asarray([p["neural_probability"] for p in predictions])
    start = perf_counter()
    ev = evaluate_dynamic_symbolic_trajectory(
        seed=arm.seed, X=X, y_true=y, neural_probability=scores,
        feature_names=feature_names, trajectory=arm)
    elapsed = perf_counter()-start
    if isinstance(arm, SymbolicArmTrajectory):
        checks = [(m.validation_completion_clock, x["status"]) for m in arm.maintenance
                  if m.lifecycle and m.lifecycle.lifecycle
                  for x in m.lifecycle.lifecycle.staleness_snapshot]
        result = dict(seed=arm.seed, arm=arm.arm, variant="R", status="valid",
                      snapshot_sha256=snapshot_sha256, arm_sha256=arm_sha256,
                      windows={name: _window(arm, y, ev, checks, a, b)
                               for name, a, b in (("full", 0, ROWS), ("pre", 0, BOUNDARY),
                                                  ("post", BOUNDARY, ROWS))})
    else:
        result = supplementary_report(arm, ev, y, sealed_arm_sha256=arm_sha256,
                                      snapshot_sha256=snapshot_sha256, shared_probabilities=scores)
    return dict(result, evaluator_seconds=elapsed)


def paired_summary(left, right):
    """One predeclared comparison. Preserve every failure without partial averages."""
    def index(items):
        by_seed = {}
        for item in items:
            seed = item["seed"]
            if (type(seed) is not int or seed not in range(5) or seed in by_seed
                    or item["status"] not in {"valid", "failed", "blocked", "invalid"}):
                raise ValueError("Invalid seed record")
            by_seed[seed] = item
        if len(by_seed) != 5:
            raise ValueError("All five seed dispositions required")
        return by_seed
    lhs, rhs = index(left), index(right)
    rows = []
    comparison = None
    for seed in range(5):
        a, b = lhs[seed], rhs[seed]
        row = dict(seed=seed, left=a["status"], right=b["status"],
                   left_reason=a.get("reason"), right_reason=b.get("reason"), difference=None)
        if a["status"] == b["status"] == "valid":
            pair = (a["variant"], a["arm"], b["variant"], b["arm"])
            if (not a["snapshot_sha256"] or a["snapshot_sha256"] != b["snapshot_sha256"]
                    or comparison is not None and pair != comparison
                    or not (pair == ("S-CF-D", "d_drift", "S-CF-P", "d_periodic")
                            or b["variant"] == "R" and a["arm"] == b["arm"]
                            and a["arm"] in {"d_drift", "d_periodic"}
                            and a["variant"] in {"S-H5", "S-CF-D" if a["arm"] == "d_drift" else "S-CF-P"})):
                raise ValueError("Unmatched comparison")
            comparison = pair
            delta = {}
            for key in ("mcc", "mcsc"):
                x, y = a["windows"]["post"][key], b["windows"]["post"][key]
                if any(v is None or not isfinite(v) or not (-1 if key == "mcc" else 0) <= v <= 1
                       for v in (x, y)):
                    raise ValueError("Invalid post-regime endpoint")
                delta[key] = x-y
            row["difference"] = delta
        rows.append(row)
    summary = None
    if all(r["difference"] is not None for r in rows):
        summary = {}
        for key in ("mcc", "mcsc"):
            values = [r["difference"][key] for r in rows]
            summary[key] = dict(mean=mean(values), median=median(values),
                                minimum=min(values), maximum=max(values))
    return dict(comparison=comparison, paired_seeds=rows, descriptive=summary)
