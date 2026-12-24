"""Statistics of the analysis plan (protocol 8). Nothing here knows what the numbers mean.

Functions that take differences `d` use the last axis as seeds, so that simulations can pass
many samples at once.
"""
from itertools import combinations
from math import factorial

import numpy as np
from scipy import optimize, special, stats

from .seeds import _first_64_bits, generator
from .settings import BOOTSTRAP, FLIPS, GROUPS, TRIM

FIXED = _first_64_bits("v2:analysis")  # the one random seed of the analysis


# ------------------------------------------------------------------ one sample of differences
def summary(d):
    """Mean, standard error and degrees of freedom."""
    d = np.asarray(d, np.float64)
    n = d.shape[-1]
    return d.mean(-1), d.std(-1, ddof=1) / np.sqrt(n), n - 1


def trimmed_summary(d, trim=TRIM):
    """The same for the trimmed mean: Yuen's standard error from the winsorised variance."""
    d = np.sort(np.asarray(d, np.float64), axis=-1)
    n = d.shape[-1]
    g = int(trim * n)
    h = n - 2 * g
    w = np.clip(d, d[..., g : g + 1], d[..., n - g - 1 : n - g])
    return d[..., g : n - g].mean(-1), np.sqrt((n - 1) * w.var(-1, ddof=1) / (h * (h - 1))), h - 1


def interval(mean, se, df, level):
    half = stats.t.ppf(0.5 + level / 2, df) * se
    return mean - half, mean + half


def _t(mean, se):
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(se > 0, mean / np.where(se > 0, se, 1), np.where(mean == 0, 0.0, np.copysign(np.inf, mean)))


def two_sided_p(mean, se, df):
    return 2 * stats.t.sf(np.abs(_t(mean, se)), df)


def tost_p(mean, se, df, margin):
    """Two one-sided tests: the larger of the two p-values."""
    return np.maximum(stats.t.sf(_t(mean + margin, se), df), stats.t.sf(_t(margin - mean, se), df))


def is_constant(d) -> bool:
    return bool(np.ptp(np.asarray(d, np.float64)) == 0)


def sign_flip_p(d, margin=None, flips=FLIPS) -> float:
    """Randomisation test on the mean; with a margin, for equivalence (the larger one-sided p)."""
    d = np.asarray(d, np.float64)
    rng = generator(FIXED)

    def share(e, statistic):
        seen, count, slack = statistic(e.mean()), 0, 1e-12 * (np.abs(e).max() or 1)
        for start in range(0, flips, 10_000):
            signs = rng.integers(0, 2, (min(10_000, flips - start), len(e)), np.int8) * 2.0 - 1
            count += int((statistic(signs @ e / len(e)) >= seen - slack).sum())
        return (1 + count) / (1 + flips)

    if margin is None:
        return share(d, np.abs)
    return max(share(d + margin, lambda m: m), share(margin - d, lambda m: m))


# ------------------------------------------------------------------ Holm
def holm(p: dict, alpha: float) -> dict:
    """Per hypothesis: the level it was tested at, whether it is rejected, and the adjusted p.

    A hypothesis that the procedure did not reach carries the level at which it stopped (8.2).
    """
    order, out, going, stopped, largest = sorted(p, key=lambda k: p[k]), {}, True, None, 0.0
    for i, k in enumerate(order):
        level = alpha / (len(order) - i)
        largest = max(largest, min(1.0, p[k] * (len(order) - i)))
        if going and p[k] > level:
            going, stopped = False, level
        out[k] = {"p": p[k], "level": level if going else stopped, "rejected": going, "p_adjusted": largest}
    return {k: out[k] for k in p}


# ------------------------------------------------------------------ seeds that behave differently
def outliers(d, margin) -> int:
    """Seeds beyond twice the margin and beyond four robust standard deviations (8.2)."""
    d = np.asarray(d, np.float64)
    centre = np.median(d, axis=-1, keepdims=True)
    robust = 1.4826 * np.median(np.abs(d - centre), axis=-1, keepdims=True)
    found = ((np.abs(d) > 2 * margin) & (np.abs(d - centre) > 4 * robust)).sum(-1)
    return int(found) if np.ndim(found) == 0 else found


def unseen_share(n: int) -> float:
    """Upper 95% bound of the share of seeds that could behave differently if none of n did."""
    return 1 - 0.05 ** (1 / n)


# ------------------------------------------------------------------ power and the seed rule
_Q = (np.arange(2_000) + 0.5) / 2_000


def tost_power(n: int, sd: float, margin: float, alpha: float) -> float:
    """Power of the t-based equivalence test at a true difference of 0, normal differences."""
    if sd == 0:
        return 1.0
    s = np.sqrt(stats.chi2.ppf(_Q, n - 1) / (n - 1))  # sample SD in units of sd, equally likely values
    room = margin * np.sqrt(n) / sd - stats.t.ppf(1 - alpha, n - 1) * s
    return float(np.mean(np.where(room > 0, 2 * special.ndtr(np.maximum(room, 0)) - 1, 0)))


# ------------------------------------------------------------------ Shapley values
def shapley(value) -> tuple:
    """Exact values and pairwise interaction indices of the four groups.

    `value` maps each frozenset of groups to a number or to an array over seeds.
    """
    n, single, pair = len(GROUPS), {}, {}
    others = lambda *g: [frozenset(c) for k in range(n) for c in combinations([x for x in GROUPS if x not in g], k)]
    for g in GROUPS:
        single[g] = sum(
            factorial(len(s)) * factorial(n - len(s) - 1) / factorial(n) * (value[s | {g}] - value[s]) for s in others(g)
        )
    for a, b in combinations(GROUPS, 2):
        pair[a, b] = sum(
            factorial(len(s)) * factorial(n - len(s) - 2) / factorial(n - 1)
            * (value[s | {a, b}] - value[s | {a}] - value[s | {b}] + value[s])
            for s in others(a, b)
        )  # fmt: skip
    return single, pair


# ------------------------------------------------------------------ synthesis across scenarios
def _reml(y, v):
    """Between-scenario variance by restricted maximum likelihood."""

    def loss(t):
        w = 1 / (v + t)
        mean = (w * y).sum() / w.sum()
        return 0.5 * (-np.log(w).sum() + np.log(w.sum()) + (w * (y - mean) ** 2).sum())

    top = 10 * max(np.var(y, ddof=1), v.max())
    grid = np.r_[0, np.geomspace(top * 1e-10, top, 200)]
    values = [loss(t) for t in grid]
    i = int(np.argmin(values))
    found = optimize.minimize_scalar(
        loss, bounds=(grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]), method="bounded",
        options={"xatol": top * 1e-13},
    )  # fmt: skip
    return float(found.x) if found.fun < values[i] else float(grid[i])


def synthesis(y, se) -> dict:
    """Random-effects estimate with the modified Hartung-Knapp-Sidik-Jonkman interval (8.4)."""
    y, v = np.asarray(y, np.float64), np.asarray(se, np.float64) ** 2
    k = len(y)
    tau2 = _reml(y, v)
    w = 1 / (v + tau2)
    mean = float((w * y).sum() / w.sum())
    q = float((w * (y - mean) ** 2).sum() / (k - 1))
    error = float(np.sqrt(max(1.0, q) / w.sum()))
    fixed = 1 / v
    typical = (k - 1) * fixed.sum() / (fixed.sum() ** 2 - (fixed**2).sum())
    out = {
        "k": k, "mean": mean, "se": error, "tau2": tau2, "i2": tau2 / (tau2 + typical), "q": q,
        "ci95": interval(mean, error, k - 1, 0.95), "ci90": interval(mean, error, k - 1, 0.90), "prediction95": None,
    }  # fmt: skip
    if k >= 4:
        out["prediction95"] = interval(mean, np.sqrt(tau2 + error**2), k - 2, 0.95)
    return out


# ------------------------------------------------------------------ joint region of RQ4
def joint_region(a, b, draws=BOOTSTRAP) -> dict:
    """95% bootstrap region of two seed means: an ellipse (centre, covariance, squared radius)."""
    pairs = np.c_[np.asarray(a, np.float64), np.asarray(b, np.float64)]
    rng = generator(FIXED)
    means = pairs[rng.integers(0, len(pairs), (draws, len(pairs)))].mean(axis=1)
    centre, cov = means.mean(axis=0), np.cov(means.T)
    if np.linalg.matrix_rank(cov) < 2:
        return {"centre": centre.tolist(), "covariance": cov.tolist(), "radius2": None}
    e = means - centre
    distance = np.einsum("ij,ij->i", e @ np.linalg.inv(cov), e)
    return {"centre": centre.tolist(), "covariance": cov.tolist(), "radius2": float(np.quantile(distance, 0.95))}
