"""The two monitors and the clocks at which an arm opens an opportunity (protocol 4, 5.2, 5.3)."""
from dataclasses import dataclass

import numpy as np

from .seeds import derive, generator
from .settings import Design

RISE, FALL = "rise", "fall"


class Monitor:
    """ADWIN of river, together with the direction of a detected change.

    ADWIN drops the older part of its window when it detects a change. The change is a rise if the
    mean of what it kept is above the mean of what it dropped (5.2). The class in river then starts
    again from an empty window at the next value, after a rise and after a fall alike.
    """

    def __init__(self, d: Design):
        from river.drift import ADWIN

        self._make = lambda: ADWIN(delta=d.adwin_delta, clock=d.adwin_clock)
        self.reset()

    def reset(self):
        self._adwin = self._make()
        self._sum = self._width = 0.0

    def update(self, value: float):
        a = self._adwin
        if a.drift_detected:
            self._sum = self._width = 0.0
        a.update(value)
        total, width = self._sum + value, self._width + 1
        self._sum, self._width = a.total, a.width
        if not a.drift_detected:
            return None
        dropped = width - a.width
        return RISE if a.total / a.width > (total - a.total) / dropped else FALL


# ------------------------------------------------------------------ label-free monitor
def shift_statistic(train_x, dev_x, x) -> np.ndarray:
    """Squared Mahalanobis distance to the training data, mapped through its distribution on
    the development rows. Close to uniform on [0, 1] without a shift (5.3)."""
    from sklearn.covariance import ledoit_wolf

    centre = train_x.mean(axis=0, dtype=np.float64)
    covariance, _ = ledoit_wolf(train_x.astype(np.float64) - centre, assume_centered=True)
    factor = np.linalg.cholesky(covariance)

    def distance(v):
        return (np.linalg.solve(factor, (v - centre).T) ** 2).sum(axis=0)

    known = np.sort(distance(dev_x))
    return np.searchsorted(known, distance(x), "right") / len(known)


@dataclass(frozen=True)
class Event:
    clock: int
    cause: str  # detection, follow-up; for arms without a monitor: schedule, lag


def input_shift_events(statistic, d: Design) -> list:
    """Detections in either direction, each with a follow-up unless a later detection replaces it."""
    monitor, follow, events = Monitor(d), None, []
    for t, value in enumerate(statistic):
        if monitor.update(float(value)) is not None:
            events.append(Event(t, "detection"))
            monitor.reset()
            follow = t + d.follow_up
        elif t == follow:
            events.append(Event(t, "follow-up"))
            follow = None
    return events


# ------------------------------------------------------------------ clocks
def first_possible(d: Design) -> int:
    """First clock at which the generation window has matured."""
    return d.generation_rows + d.latency - 1


def completion(clock: int, d: Design) -> int:
    """Clock at which the last validation label is released."""
    return clock + d.validation_rows + d.latency


def triggered(events, n_rows: int, d: Design) -> list:
    """Opportunities of a triggered arm under the hold rule (5.3) and the cap.

    Returned as events: `clock` is the row at which the opportunity opens.
    """
    opened, held, free = [], None, first_possible(d)
    for event in list(events) + [None]:
        now = n_rows if event is None else event.clock
        if held is not None and free < now and len(opened) < d.cap:
            opened.append(Event(free, held.cause))
            held, free = None, completion(free, d)
        if event is None or len(opened) == d.cap:
            break
        if now >= free:  # a transaction that ends at this row has already been completed (5.4, item 1)
            opened.append(event)
            held, free = None, completion(now, d)
        else:
            held = event
    return opened


def scheduled(scenario: str, seed: int, n_rows: int, d: Design) -> list:
    """M-per (4)."""
    spacing = n_rows // (d.cap + 2)
    first = int(generator(derive(scenario, seed, "schedule-phase")).integers(spacing, 2 * spacing))
    return [Event(first + k * spacing, "schedule") for k in range(d.cap)]


def lagged(opened, n_rows: int, d: Design):
    """M-lag (4): the opened clocks of M-drift plus 10,000 rows. Returns the clocks and how many were dropped."""
    clocks = [Event(e.clock + d.lag_rows, "lag") for e in opened]
    kept = [e for e in clocks if e.clock < n_rows]
    return kept, len(clocks) - len(kept)
