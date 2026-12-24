"""Shared small runs. All data are synthetic; windows are a tenth of the study's."""
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rulelayer.arms import replay  # noqa: E402
from rulelayer.settings import CORE_ARMS, PRIMARY  # noqa: E402
from rulelayer.synthetic import make, small  # noqa: E402
from rulelayer.trajectory import record  # noqa: E402

SMALL = replace(
    PRIMARY, latency=500, generation_rows=1_000, validation_rows=1_000, lag_rows=1_000, cooldown_min=100,
    follow_up_rows=1_000, replay_rows=1_000, anchor_rows=1_000, min_matured=200, update_steps=60, max_epochs=6,
    patience=2, shap_explained=100, shap_background=20, window=500, adwin_delta=0.05,
)  # fmt: skip
SEEDS = (1, 2)


def small_run(kind, seed, design=SMALL, arms=CORE_ARMS):
    stream, truth = make(kind, small(), n_features=12, attacks=0.2, seed=seed)
    trajectory = record(stream, seed, design)
    r, records = replay(stream, trajectory, design, arms)
    return stream, truth, trajectory, r, records


_runs = {}


def _params():
    for kind in ("service", "variant", "family"):
        for seed in SEEDS:  # one group per run: with pytest-xdist a worker then builds a run only once
            yield pytest.param((kind, seed), id=f"{kind}-{seed}", marks=pytest.mark.xdist_group(f"{kind}-{seed}"))


@pytest.fixture(params=list(_params()))
def run(request):
    """A small complete run: (stream, truth, trajectory, replay, records)."""
    if request.param not in _runs:
        _runs[request.param] = small_run(*request.param)
    return _runs[request.param]
