import numpy as np
import pytest
from itertools import permutations
from scipy import optimize
from scipy import stats as sp

from rulelayer import stats
from rulelayer.settings import COALITIONS, GROUPS

RNG = np.random.default_rng(0)


def test_t_test_and_interval_against_scipy():
    d = RNG.normal(0.02, 0.05, 40)
    m, se, df = stats.summary(d)
    r = sp.ttest_1samp(d, 0)
    assert stats.two_sided_p(m, se, df) == pytest.approx(r.pvalue)
    assert stats.interval(m, se, df, 0.99) == pytest.approx(tuple(r.confidence_interval(0.99)))


def test_tost_is_the_larger_of_two_one_sided_tests():
    d = RNG.normal(0.01, 0.05, 40)
    low = sp.ttest_1samp(d, -0.03, alternative="greater").pvalue
    high = sp.ttest_1samp(d, 0.03, alternative="less").pvalue
    p = stats.tost_p(*stats.summary(d), 0.03)
    assert p == pytest.approx(max(low, high))
    for alpha in (0.01, 0.05, 0.2):  # the test and the 1 - 2 alpha interval say the same
        lo, hi = stats.interval(*stats.summary(d), 1 - 2 * alpha)
        assert (p < alpha) == (-0.03 < lo and hi < 0.03)


def test_trimmed_mean_by_hand():
    d = np.array([1.0, 2, 3, 4, 5, 6, 7, 8, 9, 100])
    m, se, df = stats.trimmed_summary(d)
    w = np.array([3, 3, 3, 4, 5, 6, 7, 8, 8, 8.0])
    assert m == 5.5 and df == 5 and se == pytest.approx(np.sqrt(9 * w.var(ddof=1) / 30))
    assert m == pytest.approx(sp.trim_mean(d, 0.2))
    x, y = RNG.normal(size=40), np.zeros(40)  # Yuen's test in scipy has the same error for one group
    r = sp.ttest_ind(x, y + 1e-300 * np.arange(40), trim=0.2, equal_var=False)
    tm, tse, _ = stats.trimmed_summary(x)
    assert tm / tse == pytest.approx(r.statistic, rel=1e-6)


def test_sign_flip():
    d = np.array([0.5, 1.0, -0.2, 0.8, 0.3, 0.9, 0.4, 0.7])
    exact = np.mean([abs(np.dot(s, d)) >= abs(d.sum()) - 1e-12 for s in np.array(np.meshgrid(*[[-1, 1]] * 8)).T.reshape(-1, 8)])
    assert stats.sign_flip_p(d) == pytest.approx(exact, abs=0.002) and stats.sign_flip_p(d) == stats.sign_flip_p(d)
    e = RNG.normal(0.0, 0.05, 40)
    assert stats.sign_flip_p(e, margin=0.03) == pytest.approx(stats.tost_p(*stats.summary(e), 0.03), abs=0.01)
    assert stats.sign_flip_p(np.full(40, 0.5)) == pytest.approx(1 / 100_001, abs=1e-6)


def test_holm_by_hand():
    out = stats.holm({"a": 0.012, "b": 0.001, "c": 0.04, "d": 0.013, "e": 0.5}, 0.05)
    assert [out[k]["level"] for k in "bad"] == pytest.approx([0.01, 0.0125, 0.05 / 3])
    assert [out[k]["rejected"] for k in "badce"] == [True, True, True, False, False]
    assert out["c"]["level"] == out["e"]["level"] == 0.025  # it stopped at c; e was not reached
    assert out["a"]["p_adjusted"] == pytest.approx(0.048) and out["d"]["p_adjusted"] == pytest.approx(0.048)
    assert not any(v["rejected"] for v in stats.holm({"a": 1.0, "b": 1.0}, 0.05).values())
    assert stats.holm({"a": 0.0, "b": 1.0}, 0.05)["a"] == {"p": 0.0, "level": 0.025, "rejected": True, "p_adjusted": 0.0}


def test_outliers_and_unseen_seeds():
    d = np.r_[RNG.normal(0, 0.005, 39), 0.3]
    assert stats.outliers(d, 0.03) == 1 and stats.outliers(d[:39], 0.03) == 0
    assert stats.outliers(np.r_[np.zeros(39), 0.05], 0.03) == 0  # below twice the margin
    assert stats.unseen_share(40) == pytest.approx(0.072, abs=5e-4) and stats.unseen_share(120) == pytest.approx(0.025, abs=5e-4)


def test_power_figures_of_the_protocol():
    """8.5: 40 seeds suffice up to an SD of 0.051, 120 up to 0.090; and power against simulation."""
    for n, sd in ((40, 0.051), (120, 0.090)):
        largest = optimize.brentq(lambda s: stats.tost_power(n, s, 0.03, 0.01) - 0.80, 0.02, 0.2)
        assert round(largest, 3) == sd
    d = RNG.normal(0, 0.05, (40_000, 40))
    assert (stats.tost_p(*stats.summary(d), 0.03) <= 0.01).mean() == pytest.approx(stats.tost_power(40, 0.05, 0.03, 0.01), abs=0.008)
    # 8.5: a two-sided test at 0.01 detects 0.56 at 40 seeds and 0.32 at 120 with power 0.80
    for n, effect in ((40, 0.56), (120, 0.32)):
        power = 1 - sp.nct.cdf(sp.t.ppf(0.995, n - 1), n - 1, effect * np.sqrt(n))
        assert power == pytest.approx(0.80, abs=0.015)


def test_shapley_against_all_orders():
    v = {c: float(RNG.normal()) for c in COALITIONS}
    phi, pair = stats.shapley(v)
    orders = list(permutations(GROUPS))
    for g in GROUPS:
        gain = [v[frozenset(o[: o.index(g) + 1])] - v[frozenset(o[: o.index(g)])] for o in orders]
        assert phi[g] == pytest.approx(np.mean(gain))
    assert sum(phi.values()) == pytest.approx(v[frozenset(GROUPS)] - v[frozenset()])  # they add up to the recovery
    # an additive game has no interactions; a pure pair game has one
    worth = dict(zip(GROUPS, (1.0, 2.0, 3.0, 4.0)))
    phi, pair = stats.shapley({c: sum(worth[g] for g in c) for c in COALITIONS})
    assert phi == pytest.approx(worth) and all(abs(x) < 1e-12 for x in pair.values())
    phi, pair = stats.shapley({c: float({"add", "wd"} <= c) for c in COALITIONS})
    assert pair["add", "wd"] == pytest.approx(1) and phi["add"] == phi["wd"] == pytest.approx(0.5)
    assert all(abs(x) < 1e-12 for k, x in pair.items() if k != ("add", "wd"))


def test_reml_against_its_estimating_equation():
    for _ in range(20):
        k = int(RNG.integers(3, 8))
        v = RNG.uniform(0.5, 2, k) * 1e-4
        y = RNG.normal(0.02, 0.02, k)
        t = stats._reml(y, v)
        w = 1 / (v + t)
        m = (w * y).sum() / w.sum()
        # derivative of the restricted likelihood: zero at the estimate, or negative at tau2 = 0
        slope = 0.5 * (-w.sum() + (w**2).sum() / w.sum() + (w**2 * (y - m) ** 2).sum())
        assert abs(slope) < 1e-3 * w.sum() if t > 1e-12 else slope <= 1e-6 * w.sum()


def test_equal_variances_give_the_textbook_answer():
    y, se = np.array([0.01, 0.03, 0.05, 0.02]), np.full(4, 0.004)
    out = stats.synthesis(y, se)
    assert out["mean"] == pytest.approx(y.mean()) and out["tau2"] == pytest.approx(y.var(ddof=1) - 0.004**2, rel=1e-5)
    assert out["q"] == pytest.approx(1, rel=1e-5) and out["se"] == pytest.approx(y.std(ddof=1) / 2, rel=1e-5)
    half = sp.t.ppf(0.975, 3) * out["se"]
    assert out["ci95"] == pytest.approx((y.mean() - half, y.mean() + half))
    far = sp.t.ppf(0.975, 2) * np.sqrt(out["tau2"] + out["se"] ** 2)
    assert out["prediction95"] == pytest.approx((y.mean() - far, y.mean() + far))
    assert out["i2"] == pytest.approx(out["tau2"] / (out["tau2"] + 0.004**2))


def test_no_interval_narrower_than_the_fixed_one():
    y, se = np.array([0.02, 0.0201, 0.0199]), np.full(3, 0.01)  # agree far better than chance
    out = stats.synthesis(y, se)
    assert out["tau2"] == 0 and out["q"] < 1 and out["se"] == pytest.approx(0.01 / np.sqrt(3))
    assert out["prediction95"] is None  # fewer than four scenarios


def test_joint_region_holds_95_percent():
    a = RNG.normal(size=40)
    b = 0.5 * a + RNG.normal(size=40)
    r = stats.joint_region(a, b)
    assert r["centre"] == pytest.approx([a.mean(), b.mean()], abs=0.01)
    assert r["radius2"] == pytest.approx(sp.chi2.ppf(0.95, 2), rel=0.05)
    assert stats.joint_region(a, 2 * a)["radius2"] is None or stats.joint_region(np.zeros(5), np.zeros(5))["radius2"] is None
