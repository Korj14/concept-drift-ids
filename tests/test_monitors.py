import numpy as np
import pytest
from conftest import SMALL
from dataclasses import replace

from rulelayer import monitors
from rulelayer.monitors import FALL, RISE, Event, Monitor, completion, first_possible, lagged, scheduled, triggered
from rulelayer.settings import PRIMARY, design_for


def detections(values):
    m = Monitor(PRIMARY)
    return [(i, r) for i, r in enumerate(m.update(float(v)) for v in values) if r]


def test_direction_of_a_change():
    rng = np.random.default_rng(0)
    up = np.r_[rng.random(3000) < 0.05, rng.random(2000) < 0.30]
    down = np.r_[rng.random(3000) < 0.30, rng.random(2000) < 0.05]
    assert [r for _, r in detections(up)] == [RISE] and detections(up)[0][0] >= 3000
    assert [r for _, r in detections(down)] == [FALL]
    both = [r for _, r in detections(np.r_[down, rng.random(2000) < 0.30])]
    assert both == [FALL, RISE]  # the class starts afresh after a detection; the direction stays right


def test_checks_come_every_32_rows():
    rng = np.random.default_rng(1)
    clocks = [i for i, _ in detections(np.r_[rng.random(2000) < 0.1, rng.random(500) < 0.9])]
    assert clocks and all((i + 1) % 32 == 0 for i in clocks[:1])


def test_clocks_of_the_protocol():
    assert first_possible(PRIMARY) == 14_999 and completion(20_000, PRIMARY) == 35_000
    for seed in range(1000, 1050):
        clocks = [e.clock for e in scheduled("SC1", seed, 120_000, PRIMARY)]
        assert 20_000 <= clocks[0] < 40_000 and np.diff(clocks).tolist() == [20_000] * 3
        assert completion(clocks[-1], PRIMARY) <= 120_000
    firsts = {scheduled("SC1", s, 120_000, PRIMARY)[0].clock for s in range(1000, 1050)}
    assert len(firsts) > 40  # the phase is drawn per seed
    sc5 = [e.clock for e in scheduled("SC5", 5000, 443_500, design_for("SC5"))]
    assert len(sc5) == 12 and set(np.diff(sc5)) == {31_678} and 31_678 <= sc5[0] < 63_356


@pytest.mark.parametrize("module", ["latency-0", "latency-10000", "horizon-5000", "horizon-15000"])
def test_schedule_never_meets_a_pending_transaction(module):
    d = design_for("SC1", module)
    clocks = [e.clock for e in scheduled("SC1", 1000, 120_000, d)]
    assert clocks[0] >= first_possible(d) and all(b >= completion(a, d) for a, b in zip(clocks, clocks[1:]))
    assert completion(20_000 + 3 * 20_000, d) <= 120_000


def row_by_row(events, n, d):
    """The hold rule as it is written: look at every row."""
    at, held, busy, opened = {e.clock: e for e in events}, None, -1, []
    for t in range(n):
        held = at.get(t, held)
        if held and t >= busy and t - d.latency + 1 >= d.generation_rows and len(opened) < d.cap:
            opened.append(Event(t, held.cause))
            held, busy = None, t + d.validation_rows + d.latency
    return opened


def test_hold_rule_equals_the_row_by_row_version():
    d = replace(SMALL, cap=3)
    rng = np.random.default_rng(5)
    for trial in range(300):
        clocks = np.unique(rng.integers(0, 9_000, rng.integers(0, 12)))
        if trial % 3 == 0:  # events exactly on the critical clocks
            clocks = np.unique(np.r_[clocks, 1_499, 2_999, 4_499])
        events = [Event(int(c), str(rng.choice(["detection", "follow-up"]))) for c in clocks]
        assert triggered(events, 9_000, d) == row_by_row(events, 9_000, d)


def test_lag_drops_clocks_beyond_the_stream():
    kept, dropped = lagged([Event(50_000, "detection"), Event(111_000, "detection")], 120_000, PRIMARY)
    assert [e.clock for e in kept] == [60_000] and dropped == 1


def test_input_shift_statistic_is_uniform_without_a_shift_and_reacts_to_one():
    rng = np.random.default_rng(0)
    draw = lambda n, m=0: rng.normal(m, 1, (n, 10)).astype(np.float32)
    s = monitors.shift_statistic(draw(5000), draw(5000), np.concatenate([draw(5000), draw(5000, 0.7)]))
    assert abs(s[:5000].mean() - 0.5) < 0.02 and s[5000:].mean() > 0.7 and 0 <= s.min() and s.max() <= 1
    events = monitors.input_shift_events(s, PRIMARY)
    assert events[0].cause == "detection" and 5000 <= events[0].clock < 5500


def test_label_free_follow_up_is_replaced_by_a_later_detection(monkeypatch):
    fired = {100, 900, 5_000}

    class Fake:
        def __init__(self, d):
            self.t = -1

        def update(self, v):
            self.t += 1
            return RISE if self.t in fired else None

        def reset(self):
            pass

    monkeypatch.setattr(monitors, "Monitor", Fake)
    events = monitors.input_shift_events(np.zeros(8_000), SMALL)  # follow-up after 1,500 rows
    assert events == [Event(100, "detection"), Event(900, "detection"), Event(2_400, "follow-up"),
                      Event(5_000, "detection"), Event(6_500, "follow-up")]  # fmt: skip
