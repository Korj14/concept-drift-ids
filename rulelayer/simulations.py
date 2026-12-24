"""How often the study's decision rules err, by simulation with invented numbers (protocol 8.5, 10.1).

    python -m rulelayer.simulations

It uses the same functions as the analysis. `carriers` is the share of seeds that carry the whole
effect; the other seeds then have none.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from . import stats
from .blinded import STEP, STRICTEST, blinded_sd, largest_sd
from .seeds import _first_64_bits, generator
from .settings import FIRST_SEEDS, MARGIN_MCC, MAX_SEEDS

SIZES = np.arange(FIRST_SEEDS, MAX_SEEDS + 1, STEP)


def draw(rng, shape, mean, sd, carriers):
    d = rng.normal(0, sd, shape)
    if not mean:
        return d
    return d + (mean if carriers == 1 else np.where(rng.random(shape) < carriers, mean / carriers, 0))


def seed_rule(mean, sd, carriers=1.0, runs=40_000) -> dict:
    """The whole path of H3: 40 seeds, re-estimation, the remaining seeds, the test, the label."""
    rng = generator(_first_64_bits(f"v2:simulation:seeds:{mean}:{sd}:{carriers}"))
    limits = np.array([largest_sd(int(n)) for n in SIZES])
    equal = label = total = under = 0
    for start in range(0, runs, 4_000):
        d = draw(rng, (min(4_000, runs - start), MAX_SEEDS), mean, sd, carriers)
        step = np.searchsorted(limits, blinded_sd(d[:, :FIRST_SEEDS]))
        under += int((step == len(SIZES)).sum())
        n = SIZES[np.minimum(step, len(SIZES) - 1)]
        total += int(n.sum())
        for size in np.unique(n):
            e = d[n == size, :size]
            passed = stats.tost_p(*stats.summary(e), MARGIN_MCC) <= STRICTEST
            shaky = stats.tost_p(*stats.trimmed_summary(e), MARGIN_MCC) > STRICTEST
            equal += int(passed.sum())
            label += int((passed & (shaky | (stats.outliers(e, MARGIN_MCC) > 0))).sum())
    p = equal / runs
    return {
        "mean": mean, "sd": sd, "carriers": carriers, "runs": runs, "equivalent": p, "error": float(np.sqrt(p * (1 - p) / runs)),
        "labelled": label / equal if equal else None, "seeds": total / runs, "underpowered": under / runs,
    }  # fmt: skip


def early_check(mean, sd, carriers=1.0, n=FIRST_SEEDS, runs=40_000) -> dict:
    """How often both streams of the early check show no visible effect."""
    rng = generator(_first_64_bits(f"v2:simulation:check:{mean}:{sd}:{carriers}:{n}"))
    quiet = np.ones(runs, bool)
    for _ in range(2):
        low, high = stats.interval(*stats.summary(draw(rng, (runs, n), mean, sd, carriers)), 0.95)
        quiet &= (-MARGIN_MCC < low) & (high < MARGIN_MCC)
    p = float(quiet.mean())
    return {"mean": mean, "sd": sd, "carriers": carriers, "n": n, "runs": runs, "no_go": p, "error": float(np.sqrt(p * (1 - p) / runs))}


def _call(job):
    return job[0](*job[1])


def everything() -> dict:
    rule = [(m, s) for s in (0.04, 0.05, 0.06, 0.08, 0.10) for m in (0.0, 0.03)]
    # the protocol's figures for few carrying seeds belong to an SD of 0.01; 0.04 is shown beside it
    few = [(0.03, s, c) for s in (0.01, 0.04) for c in (0.05, 0.10, 0.20, 0.50)]
    check = [(0.0, s, 1.0, n) for n in (40, 10) for s in (0.04, 0.05, 0.06)]
    check += [(0.03, s, 0.05, n) for s in (0.01, 0.04) for n in (40, 10)]
    jobs = [(seed_rule, a) for a in rule + few] + [(early_check, a) for a in check]
    with ProcessPoolExecutor(4) as ex:
        done = list(ex.map(_call, jobs))
    k, j = len(rule), len(rule) + len(few)
    return {"seed rule": done[:k], "few seeds carry the effect": done[k:j], "early check": done[j:]}


if __name__ == "__main__":
    json.dump(everything(), sys.stdout, indent=1)
