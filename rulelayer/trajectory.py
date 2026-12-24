"""Phase A: everything the detector does over one stream, recorded once (protocol 2, 5.2).

No rule layer exists here. The record is what every arm reads, and no arm can change it.
"""
import time
from dataclasses import dataclass, field

import numpy as np

from .detector import Detector, Preprocessor, adapt, choose_threshold, mcc, probability, train
from .monitors import RISE, Event, Monitor
from .seeds import derive, generator
from .settings import Design
from .store import hash_arrays
from .streams import Labels, Rows, Stream

AHEAD = 4096  # rows scored at once; scores of rows behind an update are thrown away unread


@dataclass
class Trajectory:
    scenario: str
    seed: int
    design: Design
    pre: Preprocessor
    tau: float
    detectors: list  # checkpoints in order of use
    starts: list  # first row that each checkpoint predicts
    logit: np.ndarray  # of the detector deployed at each row
    dev_logit: np.ndarray
    updates: list  # Event(clock, cause)
    log: dict = field(default_factory=dict)  # training history, unused detections, times

    @property
    def neural(self) -> np.ndarray:
        return (probability(self.logit) >= self.tau).astype(np.int8)

    def checkpoint(self, row: int) -> int:
        """Index of the checkpoint that predicts this row."""
        return int(np.searchsorted(self.starts, row, "right")) - 1

    def arrays(self) -> dict:
        """The whole record as plain arrays: for the file and for the hash."""
        out = {
            "tau": np.array(self.tau), "mean": self.pre.mean, "std": self.pre.std,
            "logit": self.logit, "dev_logit": self.dev_logit, "starts": np.array(self.starts, np.int64),
            "update_clock": np.array([u.clock for u in self.updates], np.int64),
            "update_cause": np.array([u.cause for u in self.updates], "U12"),
        }  # fmt: skip
        for i, detector in enumerate(self.detectors):
            out |= {f"checkpoint{i}/{k}": v for k, v in detector.weights().items()}
        return out

    def digest(self) -> str:
        arrays = self.arrays()
        return hash_arrays(np.array(sorted(arrays)), *(arrays[k] for k in sorted(arrays)))

    @classmethod
    def from_arrays(cls, scenario, seed, design, arrays, log):
        n = len(arrays["mean"])
        detectors = []
        for i in range(len(arrays["starts"])):
            mark = f"checkpoint{i}/"
            weights = {k[len(mark) :]: arrays[k] for k in arrays if k.startswith(mark)}
            detectors.append(Detector.from_weights(design.detector, n, weights))
        updates = [Event(int(c), str(k)) for c, k in zip(arrays["update_clock"], arrays["update_cause"])]
        return cls(
            scenario, seed, design, Preprocessor(arrays["mean"], arrays["std"]), float(arrays["tau"]), detectors,
            [int(s) for s in arrays["starts"]], arrays["logit"], arrays["dev_logit"], updates, log,
        )  # fmt: skip


def record(stream: Stream, seed: int, d: Design) -> Trajectory:
    named = lambda name, clock=None: derive(stream.scenario, seed, name, clock)
    began, cpu = time.perf_counter(), time.process_time()
    pre = Preprocessor.fit(stream.train_x)
    train_x, dev_x, x = pre(stream.train_x), pre(stream.dev_x), pre(stream.x)
    detector, history = train(
        d.detector, train_x, stream.train_y, dev_x, stream.dev_y,
        {k: named(k) for k in ("init", "batches", "dropout")}, d,
    )  # fmt: skip
    dev_logit = detector.logits(dev_x)
    tau = choose_threshold(probability(dev_logit), stream.dev_y)
    trained, trained_cpu = time.perf_counter(), time.process_time()

    size = min(d.anchor_rows, len(train_x))
    anchor = np.sort(generator(named("anchor")).permutation(len(train_x))[:size])
    rows, labels, n = Rows(x), Labels(stream.y, d.latency), len(stream)
    logit, decided = np.empty(n, np.float32), np.empty(n, np.int8)
    monitor, detectors, starts, updates = Monitor(d), [detector], [0], []
    unused = {"falls": [], "too_early": []}
    scored = ready = 0  # rows scored so far; first clock at which an update is possible
    held, follow = False, None
    for t in range(n):
        if t >= scored:  # 1. prediction
            end = min(t + AHEAD, n)
            logit[t:end] = detectors[-1].logits(x[t:end])
            decided[t:end] = probability(logit[t:end]) >= tau
            scored = end
        u = t - d.latency  # 2. the label released now
        if u >= starts[-1]:  # 3. the monitor reads only rows predicted by the current checkpoint
            change = monitor.update(float(decided[u] != labels.get(u, u + 1, t)[0]))
            if change == RISE and labels.matured(t) >= d.min_matured:
                held = True
            elif change is not None:
                unused["too_early" if change == RISE else "falls"].append(t)
        cause = "detection" if held and t >= ready else "follow-up" if t == follow else None
        if cause is None:
            continue
        stop = labels.matured(t)
        start = max(0, stop - d.replay_rows)
        detectors.append(
            adapt(
                detectors[-1], rows.get(start, stop, t), labels.get(start, stop, t),
                train_x[anchor], stream.train_y[anchor],
                {"update": named("update", t), "update-dropout": named("update-dropout", t)}, d,
            )  # fmt: skip
        )
        starts.append(t + 1)
        updates.append(Event(t, cause))
        monitor.reset()
        scored, held, ready = t + 1, False, t + d.cooldown
        follow = t + d.follow_up if cause == "detection" else None
    if starts[-1] >= n:  # an update at the last row predicts nothing
        starts.pop(), detectors.pop()
    log = {
        "training": history,
        "development_mcc": _score(dev_logit, tau, stream.dev_y),
        "unused_detections": unused,
        "seconds": {
            "training": trained - began, "stream": time.perf_counter() - trained,
            "training cpu": trained_cpu - cpu, "stream cpu": time.process_time() - trained_cpu,
        },
    }
    return Trajectory(stream.scenario, seed, d, pre, tau, detectors, starts, logit, dev_logit, updates, log)


def _score(logit, tau, y) -> float:
    p = probability(logit) >= tau
    return float(mcc((p & (y == 1)).sum(), (p & (y == 0)).sum(), (~p & (y == 1)).sum(), (~p & (y == 0)).sum()))
