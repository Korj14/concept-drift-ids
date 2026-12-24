from dataclasses import replace

import numpy as np
import pytest

from rulelayer.rules import (
    FAILED, PASSED, UNDECIDED, Evidence, Rule, _two_samples, distil, judge, lower, make_rule, screened, top_features,
    tree_rules, upper, weigh,
)  # fmt: skip
from rulelayer.seeds import generator
from rulelayer.settings import ATTACK, BENIGN, PRIMARY


def test_wilson_against_its_defining_equation():
    z = 1.6448536269514722
    for k, n in ((0, 30), (3, 30), (25, 25), (480, 500), (1, 1)):
        for bound, sign in ((lower(k, n), 1), (upper(k, n), -1)):
            if 0 < bound < 1:  # the bound is the share at which k is just z standard errors away
                assert (k / n - bound) * sign >= -1e-12
                assert (k / n - bound) ** 2 == pytest.approx(z * z * bound * (1 - bound) / n, abs=1e-12)
    assert (lower(0, 0), upper(0, 0)) == (0, 1)


def test_smallest_perfect_records_that_pass():
    """5.4: an attack rule needs 25 rows and a benign rule 133."""
    attack, benign = Rule(ATTACK, ((0, "<=", 1.0),)), Rule(BENIGN, ((0, "<=", 1.0),))
    first = lambda rule: next(n for n in range(1, 500) if judge(rule, Evidence(n, n, n), PRIMARY) == PASSED)
    assert (first(attack), first(benign)) == (25, 133)


def test_three_verdicts():
    rule = Rule(ATTACK, ((0, "<=", 1.0),))
    assert judge(rule, Evidence(24, 0, 0), PRIMARY) == UNDECIDED  # too few rows, however bad
    assert judge(rule, Evidence(100, 60, 100), PRIMARY) == FAILED  # imprecise
    assert judge(rule, Evidence(100, 100, 60), PRIMARY) == FAILED  # unfaithful
    assert judge(rule, Evidence(100, 80, 100), PRIMARY) == UNDECIDED
    assert judge(rule, Evidence(1000, 900, 950), PRIMARY) == PASSED
    long = Rule(ATTACK, tuple((j, "<=", 1.0) for j in range(5)))
    assert judge(long, Evidence(1000, 1000, 1000), PRIMARY) == UNDECIDED  # five conditions never pass


def test_no_fidelity_criterion_without_p1():
    rule, unfaithful = Rule(ATTACK, ((0, "<=", 1.0),)), Evidence(1000, 990, 100)
    assert judge(rule, unfaithful, PRIMARY) == FAILED
    for p in ("P1o", "P2"):
        d = replace(PRIMARY, provenance=p)
        assert judge(rule, unfaithful, d) == PASSED and screened(rule, unfaithful, d)
    assert not screened(rule, unfaithful, PRIMARY)
    assert screened(rule, Evidence(0, 0, 0), replace(PRIMARY, accept_all=True))


def test_tightest_bounds():
    rule = make_rule(1, [(3, "<=", 5.0), (1, ">", 0.5), (3, "<=", 2.0), (1, ">", 0.7), (3, ">", -1.0)])
    assert rule.conditions == ((1, ">", 0.7), (3, "<=", 2.0), (3, ">", -1.0))
    x = np.array([[0, 0.8, 0, 2.0], [0, 0.7, 0, 0.0], [0, 0.8, 0, -1.0]], np.float32)
    assert rule.covers(x).tolist() == [True, False, False]


def test_rules_are_exactly_the_leaves_of_the_tree():
    from sklearn.tree import DecisionTreeClassifier

    rng = np.random.default_rng(0)
    x = rng.normal(size=(5000, 9)).astype(np.float32).round(2)  # many values lie exactly on a bound
    y = ((x[:, 1] > 0.3) & (x[:, 4] < 0.5) | (x[:, 7] > 1.2)).astype(np.int8)
    features = np.array([1, 4, 5, 7])
    rules = tree_rules(x, y, features, 7 << 32, PRIMARY)
    tree = DecisionTreeClassifier(max_depth=4, min_samples_leaf=50, random_state=7).fit(x[:, features], y)
    covers = np.array([r.covers(x) for r in rules])
    assert (covers.sum(axis=0) == 1).all() and len(rules) == tree.get_n_leaves()
    answer = np.array([r.cls for r in rules])[covers.argmax(axis=0)]
    assert (answer == tree.predict(x[:, features])).all()
    assert all(c.sum() >= 50 for c in covers) and all(len(r.conditions) <= 4 for r in rules)


def test_samples_are_balanced_and_disjoint():
    decisions = np.r_[np.zeros(5000, int), np.ones(400, int)]
    a, b = _two_samples(decisions, (1000, 100), generator(3))
    assert (len(a), len(b)) == (1000, 100) and not set(a) & set(b)
    assert decisions[a].sum() == 400 and decisions[b].sum() == 0  # a shortage is filled from the other class
    a, b = _two_samples(np.r_[np.zeros(5000, int), np.ones(900, int)], (1000, 100), generator(3))
    assert (a >= 5000).sum() == 500 and (b >= 5000).sum() == 50
    a, b = _two_samples(np.zeros(1050, int), (1000, 100), generator(3))
    assert (len(a), len(b)) == (1000, 50)


def test_ties_between_features_go_to_the_lower_index():
    assert top_features(np.array([1.0, 3.0, 1.0, 3.0, 0.5]), 3).tolist() == [0, 1, 3]


def test_p2_never_touches_the_detector():
    class Forbidden:
        def __getattr__(self, name):
            raise AssertionError("P2 asked the detector")

    rng = np.random.default_rng(0)
    x = rng.normal(size=(2000, 15)).astype(np.float32)
    y = (x[:, 2] > 1).astype(np.int8)
    d = replace(PRIMARY, provenance="P2")
    rules = distil(Forbidden(), x, None, y, (1 << 40, 2 << 40), d)
    best = max(rules, key=lambda r: r.cls * r.covers(x).sum())
    assert best.cls == ATTACK and (best.covers(x) == (y == 1)).mean() > 0.99
    assert weigh(best, best.covers(x), y, y).correct > 0


def test_one_class_gives_one_rule_that_covers_everything():
    x = np.random.default_rng(0).normal(size=(500, 5)).astype(np.float32)
    (rule,) = tree_rules(x, np.zeros(500, np.int8), np.arange(5), 0, PRIMARY)
    assert rule.cls == BENIGN and rule.conditions == () and rule.covers(x).all()
