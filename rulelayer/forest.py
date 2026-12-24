"""The outside reference: an adaptive random forest (protocol 4.1)."""
import time

import numpy as np

from .detector import Preprocessor, choose_threshold
from .seeds import derive, seed32
from .settings import Design
from .streams import Labels, Stream


def run_forest(stream: Stream, seed: int, d: Design) -> dict:
    """river's ARFClassifier with its defaults. It learns the training rows once, in order. In the
    stream it scores row t first and then learns the row whose label is released at t."""
    from river.forest import ARFClassifier

    began = time.perf_counter()
    model = ARFClassifier(seed=seed32(derive(stream.scenario, seed, "forest")))
    pre, names = Preprocessor.fit(stream.train_x), range(len(stream.features))
    as_dicts = lambda x: [dict(zip(names, row)) for row in pre(x).astype(np.float64).tolist()]
    attack = lambda row: model.predict_proba_one(row).get(1, 0.0)  # a class not seen yet counts as 0

    for row, y in zip(as_dicts(stream.train_x), stream.train_y.tolist()):
        model.learn_one(row, y)
    development = np.array([attack(row) for row in as_dicts(stream.dev_x)])
    tau = choose_threshold(development, stream.dev_y)

    rows, labels, score = as_dicts(stream.x), Labels(stream.y, d.latency), np.empty(len(stream))
    for t in range(len(rows)):
        score[t] = attack(rows[t])
        if (u := t - d.latency) >= 0:
            model.learn_one(rows[u], int(labels.get(u, u + 1, t)[0]))
    return {"score": score, "tau": tau, "seconds": time.perf_counter() - began}
