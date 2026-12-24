"""A scenario as the system sees it, and the label store.

`Stream` holds what a run may use. It has no field for the boundary: that lives in `Truth`, which only
the evaluator loads (protocol 2, 9). Labels of the stream can be read only through `Labels`, which
refuses to release a label before its time (5.2).
"""
from dataclasses import dataclass

import numpy as np

from .store import hash_arrays


class NotReleased(Exception):
    """A label was asked for before its release, or a row before its arrival."""


@dataclass(frozen=True)
class Stream:
    scenario: str
    features: tuple  # names, in file order
    train_x: np.ndarray  # raw values
    train_y: np.ndarray
    dev_x: np.ndarray
    dev_y: np.ndarray
    x: np.ndarray  # the stream, raw values
    y: np.ndarray  # labels; read them through Labels

    def __len__(self):
        return len(self.x)

    def fingerprint(self) -> str:
        return hash_arrays(
            np.array(self.features), self.train_x, self.train_y, self.dev_x, self.dev_y, self.x, self.y
        )


@dataclass(frozen=True)
class Truth:
    """Evaluator only."""

    boundary: int
    y: np.ndarray
    pool: np.ndarray | None = None  # kind of traffic of each stream row
    repeated: np.ndarray | None = None  # stream rows that equal a training row, times left out (8.3)


class Labels:
    """The label of row u is released at row u + latency."""

    def __init__(self, y: np.ndarray, latency: int):
        self._y = y
        self.latency = latency

    def matured(self, t: int) -> int:
        """Number of rows whose labels are released by row t: these are rows 0 ... matured(t) - 1."""
        return max(0, min(len(self._y), t - self.latency + 1))

    def get(self, start: int, stop: int, t: int) -> np.ndarray:
        """Labels of rows start ... stop - 1, as known at row t."""
        if start < 0 or stop > self.matured(t):
            raise NotReleased(f"rows {start}-{stop - 1} at row {t}, latency {self.latency}")
        return self._y[start:stop]


class Rows:
    """Features of rows that have arrived by row t."""

    def __init__(self, x: np.ndarray):
        self._x = x

    def __len__(self):
        return len(self._x)

    def get(self, start: int, stop: int, t: int) -> np.ndarray:
        if start < 0 or stop > t + 1:
            raise NotReleased(f"features of rows {start}-{stop - 1} at row {t}")
        return self._x[start:stop]
