"""The two computations that may touch sealed outcomes before Stage 6: the number of seeds (protocol
8.5) and the verdict of the early check (10.1). Each returns its answer and nothing else."""
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq

from . import stats
from .analysis import MAX_EXCLUDED
from .settings import FIRST_SEEDS, MARGIN_MCC, MAX_SEEDS

STRICTEST = 0.01  # Holm level of family A
POWER = 0.80
STEP = 10


@lru_cache
def largest_sd(n: int) -> float:
    """Largest SD of the differences at which n seeds give a power of 0.80."""
    return brentq(lambda s: stats.tost_power(n, s, MARGIN_MCC, STRICTEST) - POWER, 1e-3, 1.0, xtol=1e-10)


def blinded_sd(d):
    """Square root of the second moment about zero of the H3 differences."""
    d = np.asarray(d, np.float64)
    return np.sqrt((d**2).sum(-1) / (d.shape[-1] - 1))


def seeds_needed(d, n_max: int = MAX_SEEDS) -> dict:
    """`d`: the H3 differences of the first seeds that did not fail."""
    s = blinded_sd(d)
    for n in range(FIRST_SEEDS, n_max + 1, STEP):
        if s <= largest_sd(n):
            return {"n_final": n, "underpowered": False}
    return {"n_final": n_max, "underpowered": True}


def without_visible_effect(delta1, coverage) -> bool:
    """One stream of the early check. `coverage`: share of pre rows that F decides by rule."""
    if np.mean(np.asarray(coverage) < 0.01) > 0.5:  # the rule layer is not exercised
        return True
    low, high = stats.interval(*stats.summary(delta1), 0.95)
    return bool(-MARGIN_MCC < low and high < MARGIN_MCC)


def early_verdict(streams: dict, planned: int = FIRST_SEEDS) -> str:
    """`streams`: {name: (delta1 per seed, coverage per seed)} of the seeds that did not fail."""
    for delta1, _ in streams.values():
        if planned - len(delta1) > MAX_EXCLUDED * planned:
            return "no verdict"
    return "no-go" if all(without_visible_effect(*s) for s in streams.values()) else "go"
