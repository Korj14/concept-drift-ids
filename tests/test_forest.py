import numpy as np
from conftest import SMALL
from dataclasses import replace

from rulelayer.forest import run_forest
from rulelayer.synthetic import make


def stream(seed=1):
    return make("variant", {"train": 1200, "dev": 400, "pre": 500, "post": 700, "ramp": 1}, 9, 0.2, seed)[0]


def test_forest_uses_late_labels_and_nothing_later():
    s, d = stream(), replace(SMALL, latency=200)
    a, cut = run_forest(s, 1, d), 800
    assert ((a["score"] >= a["tau"]) == s.y).mean() > 0.8 and 0 <= a["score"].min() <= a["score"].max() <= 1
    x, y = s.x.copy(), s.y.copy()
    x[cut + 1 :] = 0
    y[cut - 200 :] ^= 1  # the label of row cut - 200 is learned after row cut has been scored
    b = run_forest(replace(s, x=x, y=y), 1, d)
    assert (a["score"][: cut + 1] == b["score"][: cut + 1]).all() and a["tau"] == b["tau"]
    y = s.y.copy()
    y[cut - 201] ^= 1  # this one is known at row cut
    c = run_forest(replace(s, y=y), 1, d)
    assert (a["score"][:cut] == c["score"][:cut]).all() and (a["score"][cut:] != c["score"][cut:]).any()


def test_forest_repeats_with_its_seed():
    s = stream()
    a, b, c = (run_forest(s, k, SMALL)["score"] for k in (1, 1, 2))
    assert (a == b).all() and (a != c).any()
