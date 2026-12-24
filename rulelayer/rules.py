"""Rules, their evidence, the gate, and how rules are made (protocol 5.1, 5.4, 5.6, 6)."""
from dataclasses import dataclass

import numpy as np
from scipy.stats import norm

from .seeds import generator, seed32
from .settings import ATTACK, BENIGN, Design

Z = float(norm.ppf(0.95))  # one-sided 95%
PASSED, UNDECIDED, FAILED = "passed", "undecided", "failed"


# ------------------------------------------------------------------ Wilson bounds
def wilson(k, n):
    """One-sided 95% lower and upper bound of k successes in n trials. Without trials: 0 and 1."""
    k, n = np.asarray(k, np.float64), np.asarray(n, np.float64)
    m = np.where(n > 0, n, 1.0)
    p = k / m
    centre = p + Z * Z / (2 * m)
    half = Z * np.sqrt(p * (1 - p) / m + Z * Z / (4 * m * m))
    low = np.clip((centre - half) / (1 + Z * Z / m), 0, 1)
    high = np.clip((centre + half) / (1 + Z * Z / m), 0, 1)
    return np.where(n > 0, low, 0.0), np.where(n > 0, high, 1.0)


def lower(k, n) -> float:
    return float(wilson(k, n)[0])


def upper(k, n) -> float:
    return float(wilson(k, n)[1])


# ------------------------------------------------------------------ rules
@dataclass(frozen=True)
class Rule:
    """A conjunction of conditions (feature index, "<=" or ">", bound) on preprocessed features."""

    cls: int
    conditions: tuple

    @property
    def text(self) -> str:
        """The canonical text. It settles ties, so it never depends on how the rule was built."""
        body = " and ".join(f"f{j:03d} {op} {bound!r}" for j, op, bound in self.conditions) or "always"
        return f"if {body} then {'attack' if self.cls == ATTACK else 'benign'}"

    def covers(self, x: np.ndarray) -> np.ndarray:
        """Compared in double precision, exactly as scikit-learn compares when it applies a tree."""
        mask = np.ones(len(x), bool)
        for j, op, bound in self.conditions:
            column = x[:, j].astype(np.float64)
            mask &= column <= bound if op == "<=" else column > bound
        return mask

    def describe(self, names, original) -> str:
        """In original units, for people."""
        body = " and ".join(f"{names[j]} {op} {original(j, b):.6g}" for j, op, b in self.conditions) or "always"
        return f"IF {body} THEN {'attack' if self.cls == ATTACK else 'benign'}"


def make_rule(cls: int, path) -> Rule:
    """Repeated bounds on one feature are reduced to the tightest (5.1, step 3)."""
    tight = {}
    for j, op, bound in path:
        key = (int(j), op)
        bound = float(bound)
        if key in tight:
            bound = min(bound, tight[key]) if op == "<=" else max(bound, tight[key])
        tight[key] = bound
    return Rule(int(cls), tuple((j, op, b) for (j, op), b in sorted(tight.items())))


# ------------------------------------------------------------------ evidence and verdicts
@dataclass(frozen=True)
class Evidence:
    """What one rule did on one set of rows."""

    covered: int
    correct: int
    agreeing: int  # with the detector

    @property
    def precision_bounds(self):
        return lower(self.correct, self.covered), upper(self.correct, self.covered)

    @property
    def fidelity_bounds(self):
        return lower(self.agreeing, self.covered), upper(self.agreeing, self.covered)


def weigh(rule: Rule, mask, y, neural) -> Evidence:
    n = int(mask.sum())
    return Evidence(n, int((y[mask] == rule.cls).sum()), int((neural[mask] == rule.cls).sum()))


def judge(rule: Rule, ev: Evidence, d: Design) -> str:
    """Passed, failed or undecided (5.4, items 6 and 7). P1o and P2 have no fidelity criterion (6)."""
    if ev.covered < d.min_cover:
        return UNDECIDED
    bar = d.bar(rule.cls)
    low, high = ev.precision_bounds
    f_low, f_high = ev.fidelity_bounds
    if high < bar or (d.uses_fidelity and f_high < d.bar_fidelity):
        return FAILED
    if low >= bar and (not d.uses_fidelity or f_low >= d.bar_fidelity) and len(rule.conditions) <= d.max_conditions:
        return PASSED
    return UNDECIDED


def screened(rule: Rule, ev: Evidence, d: Design) -> bool:
    """Whether a leaf becomes a candidate, on the generation evidence (5.6)."""
    if d.accept_all:
        return True
    if ev.covered < d.min_cover or ev.correct / ev.covered < d.bar(rule.cls):
        return False
    return not d.uses_fidelity or ev.agreeing / ev.covered >= d.bar_fidelity


# ------------------------------------------------------------------ making rules
def _two_samples(decisions, sizes, rng):
    """Disjoint row samples, each half from either decision as far as available (5.1; Stage 3).

    The first sample is served first. A shortage in one class is filled from the other.
    """
    pools = [list(rng.permutation(np.flatnonzero(decisions == c))) for c in (BENIGN, ATTACK)]
    samples = []
    for size in sizes:
        size = min(size, len(pools[0]) + len(pools[1]))
        want = [size - size // 2, size // 2]
        for a, b in ((0, 1), (1, 0)):
            missing = max(0, want[a] - len(pools[a]))
            want[a] -= missing
            want[b] += missing
        take = [pools[c].pop(0) for c in (0, 1) for _ in range(want[c])]
        samples.append(np.array(sorted(take), np.int64))
    return samples


def attribution_ranking(detector, x, decisions, seed64: int, d: Design) -> np.ndarray:
    """Mean absolute SHAP value of the detector's logit per feature (GradientExplainer)."""
    explained, background = _two_samples(decisions, (d.shap_explained, d.shap_background), generator(seed64))
    values = detector.gradient_shap(x[explained], x[background], seed32(seed64))
    return np.abs(values).mean(axis=0)


def information_ranking(x, labels, seed64: int) -> np.ndarray:
    from sklearn.feature_selection import mutual_info_classif

    return mutual_info_classif(x, labels, random_state=seed32(seed64))


def top_features(score: np.ndarray, k: int) -> np.ndarray:
    """The k highest, ties to the lower index; returned in ascending order of index."""
    return np.sort(np.argsort(-np.asarray(score, np.float64), kind="stable")[:k])


def tree_rules(x, target, features, seed64: int, d: Design) -> list:
    """Every leaf of the surrogate tree as a rule. A leaf split evenly counts as benign."""
    from sklearn.tree import DecisionTreeClassifier

    tree = DecisionTreeClassifier(
        criterion="gini", max_depth=d.tree_depth, min_samples_leaf=min(d.tree_min_leaf, len(x)),
        random_state=seed32(seed64),
    ).fit(x[:, features], target)  # fmt: skip
    t, rules = tree.tree_, []

    def walk(node, path):
        if t.children_left[node] < 0:
            counts = t.value[node][0]
            rules.append(make_rule(tree.classes_[int(np.argmax(counts))], path))
            return
        j, bound = features[t.feature[node]], t.threshold[node]
        walk(t.children_left[node], path + [(j, "<=", bound)])
        walk(t.children_right[node], path + [(j, ">", bound)])

    walk(0, [])
    return rules


def distil(detector, x, decisions, labels, seeds, d: Design) -> list:
    """Steps 1-3 of 5.1 on the given rows: rules from the detector (P1, P1o) or from labels (P2).

    `seeds` is (attribution or information seed, tree seed).
    """
    if d.provenance == "P2":
        score, target = information_ranking(x, labels, seeds[0]), labels
    else:
        score, target = attribution_ranking(detector, x, decisions, seeds[0], d), decisions
    return tree_rules(x, target, top_features(score, d.top_features), seeds[1], d)
