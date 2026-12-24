"""Phase A: timing of updates, no look ahead, repeatability (protocol 5.2, 5.4)."""
from dataclasses import fields, replace

import numpy as np
import pytest
from conftest import SMALL

from rulelayer import trajectory
from rulelayer.detector import probability
from rulelayer.monitors import FALL, RISE, Event, Monitor
from rulelayer.streams import Stream
from rulelayer.synthetic import make, small
from rulelayer.trajectory import Trajectory, record


def test_each_row_is_scored_by_the_checkpoint_in_force(run):
    stream, _, a, *_ = run
    x = a.pre(stream.x)
    for i, start in enumerate(a.starts):
        stop = a.starts[i + 1] if i + 1 < len(a.starts) else len(x)
        assert np.allclose(a.detectors[i].logits(x[start:stop]), a.logit[start:stop], atol=1e-4)
        assert a.checkpoint(start) == a.checkpoint(stop - 1) == i
    assert a.starts[1:] == [u.clock + 1 for u in a.updates][: len(a.starts) - 1]


def test_updates_follow_from_the_released_errors_alone(run):
    """The rules of 5.2 once more, reading one released label per row from the recorded decisions."""
    stream, _, a, *_ = run
    d, wrong = SMALL, a.neural != stream.y
    monitor, first_row, updates, last, pending, held = Monitor(d), 0, [], None, None, False
    for t in range(len(stream)):
        released = t - d.latency
        if released >= first_row and monitor.update(float(wrong[released])) == RISE and released + 1 >= d.min_matured:
            held = True
        free = last is None or t >= last + max(d.latency, d.cooldown_min)
        if held and free:
            updates.append(Event(t, "detection"))
            pending = t + d.latency + d.follow_up_rows
        elif t == pending:
            updates.append(Event(t, "follow-up"))
            pending = None
        else:
            continue
        monitor, first_row, last, held = Monitor(d), t + 1, t, False
    assert updates == a.updates and any(u.cause == "follow-up" for u in updates)


def scripted(monkeypatch, script, design, n=None):
    """Runs Phase A with a monitor that fires at the given clocks. Returns the updates and the
    rows used in each of them."""
    stream, _ = make("none", small(), n_features=9, attacks=0.2)
    clock, used = {"t": design.latency - 1}, []

    class Scripted:
        def __init__(self, d):
            pass

        def reset(self):
            clock["t"] += 0

        def update(self, value):
            # rows between an update and its first new label are not shown to the monitor
            return script.get(clock["now"])

    real_get = trajectory.Labels.get

    def watch(self, start, stop, t):
        clock["now"] = t
        return real_get(self, start, stop, t)

    def no_training(old, rx, ry, ax, ay, seeds, d):
        used.append((len(rx), len(ax)))
        return old

    monkeypatch.setattr(trajectory, "Monitor", Scripted)
    monkeypatch.setattr(trajectory.Labels, "get", watch)
    monkeypatch.setattr(trajectory, "adapt", no_training)
    quick = replace(design, max_epochs=1)
    return record(stream, 1, quick), used


def test_follow_up_and_replacement(monkeypatch):
    a, used = scripted(monkeypatch, {2_000: RISE, 3_000: RISE, 9_000: FALL}, SMALL)
    # 2,000 schedules 3,500; the detection at 3,000 replaces it by 4,500; the fall is ignored
    assert a.updates == [Event(2_000, "detection"), Event(3_000, "detection"), Event(4_500, "follow-up")]
    assert used == [(1_000, 1_000)] * 3 and a.log["unused_detections"]["falls"] == [9_000]
    assert a.starts == [0, 2_001, 3_001, 4_501]


def test_detection_and_follow_up_on_one_clock_make_one_detection_update(monkeypatch):
    a, _ = scripted(monkeypatch, {2_000: RISE, 3_500: RISE}, SMALL)
    assert a.updates == [Event(2_000, "detection"), Event(3_500, "detection"), Event(5_000, "follow-up")]


def test_too_early_detection_is_discarded(monkeypatch):
    a, used = scripted(monkeypatch, {698: RISE, 699: RISE}, SMALL)  # 199 and 200 matured rows
    assert a.log["unused_detections"]["too_early"] == [698]
    assert a.updates[0] == Event(699, "detection") and used[0] == (200, 1_000)


def test_cooldown_holds_a_detection(monkeypatch):
    d = replace(SMALL, latency=0, cooldown_min=100)
    a, _ = scripted(monkeypatch, {2_000: RISE, 2_050: RISE}, d)
    assert a.updates[:2] == [Event(2_000, "detection"), Event(2_100, "detection")]
    assert a.updates[2] == Event(3_100, "follow-up")


def test_same_seed_same_record_other_seed_other_record():
    stream, _ = make("service", small(), n_features=12, attacks=0.2, seed=1)
    a, b, c = record(stream, 1, SMALL), record(stream, 1, SMALL), record(stream, 2, SMALL)
    assert a.digest() == b.digest() != c.digest()
    again = Trajectory.from_arrays(stream.scenario, 1, SMALL, a.arrays(), a.log)
    assert again.digest() == a.digest() and again.updates == a.updates


def test_nobody_can_ask_for_the_boundary():
    assert "boundary" not in {f.name for f in fields(Stream)} | {f.name for f in fields(Trajectory)}


@pytest.mark.parametrize("cut", [5_300, 8_000])
def test_the_past_does_not_depend_on_the_future(cut):
    stream, _ = make("variant", small(), n_features=12, attacks=0.2, seed=1)
    a = record(stream, 1, SMALL)
    x, y = stream.x.copy(), stream.y.copy()
    x[cut + 1 :] = np.random.default_rng(0).permutation(x[cut + 1 :]) * 3 + 1  # rows that have not arrived
    y[cut - SMALL.latency + 1 :] ^= 1  # labels that are not released yet
    b = record(replace(stream, x=x, y=y), 1, SMALL)
    assert (a.logit[: cut + 1] == b.logit[: cut + 1]).all() and a.tau == b.tau
    past = lambda t: [u for u in t.updates if u.clock <= cut]
    assert past(a) == past(b) and past(a)
    assert (probability(a.logit) != probability(b.logit)).any()  # the change was a real one
