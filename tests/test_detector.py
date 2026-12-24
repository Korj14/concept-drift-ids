import numpy as np
import pytest
import torch

from rulelayer.detector import Detector, Preprocessor, adapt, choose_threshold, log_loss, mcc, probability, train
from rulelayer.settings import PRIMARY
from dataclasses import replace

QUICK = replace(PRIMARY, max_epochs=3, update_steps=20)
KINDS = ("B1", "B2", "B2-fallback")


def data(n=1200, m=10, seed=0):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, m)).astype(np.float32)
    return x, (x[:, 0] + 0.5 * x[:, 1] > 1).astype(np.int8)


def test_preprocessing():
    train_x = np.array([[0.0, 5, -1], [10, 5, 100], [1000, 5, 3]])
    p = Preprocessor.fit(train_x)
    z = np.sign(train_x) * np.log(1 + np.abs(train_x))
    want = (z - z.mean(0)) / z.std(0).clip(1e-9)
    assert np.allclose(p(train_x)[:, [0, 2]], want[:, [0, 2]], atol=1e-6)
    # a constant column must give 0 although its computed deviation is not exactly 0
    assert z[:, 1].std() > 0 and (p(train_x)[:, 1] == 0).all()
    assert p(np.array([[1e300, 7, -1e300]])).tolist() == [[10, 0, -10]]
    assert (p(np.array([[1.0, 999, 1]]))[:, 1] == 0).all()  # constant in training: always 0
    for value in (-5.0, 0.0, 3.5, 12345.6):  # a bound can be given in the original unit
        z = (np.sign(value) * np.log1p(abs(value)) - p.mean[2]) / p.std[2]
        assert p.original(2, z) == pytest.approx(value, abs=1e-6)


def test_preprocessing_uses_training_rows_only_and_keeps_order():
    x = np.random.default_rng(0).lognormal(size=(100, 3))
    p = Preprocessor.fit(x[:50])
    assert (p.mean == Preprocessor.fit(x[:50].copy()).mean).all()
    column = np.sort(x[:, 1])
    assert (np.diff(p(np.c_[column, column, column])[:, 1]) >= 0).all()


def test_mcc_against_the_library():
    from sklearn.metrics import matthews_corrcoef

    rng = np.random.default_rng(0)
    for _ in range(50):
        y, p = rng.random(200) < 0.1, rng.random(200) < 0.15
        counts = ((p & y).sum(), (p & ~y).sum(), (~p & y).sum(), (~p & ~y).sum())
        assert mcc(*counts) == pytest.approx(matthews_corrcoef(y, p), abs=1e-12)
    assert mcc(0, 0, 10, 90) == 0


def test_threshold_rule():
    from sklearn.metrics import matthews_corrcoef

    rng = np.random.default_rng(0)
    y = (rng.random(3000) < 0.1).astype(int)
    score = np.clip(rng.normal(0.3 + 0.35 * y, 0.15), 0, 1).round(2)  # scores exactly on the grid
    values = [matthews_corrcoef(y, score >= k / 100) for k in range(1, 100)]
    best = [k for k in range(1, 100) if values[k - 1] >= max(values) - 1e-12]
    assert choose_threshold(score, y) == min(best, key=lambda k: (abs(k - 50), k)) / 100
    assert choose_threshold([0.1, 0.9], [0, 1]) == 0.5
    assert choose_threshold([0.1, 0.45, 0.55, 0.9], [0, 0, 1, 1]) == 0.5
    assert choose_threshold([0.1, 0.505, 0.9], [0, 0, 1]) == 0.51
    assert choose_threshold([0.1, 0.495, 0.9], [0, 1, 1]) == 0.49


def test_probability():
    assert probability(0.0) == 0.5 and 0 < probability(-700.0) < 1e-300 and probability(50.0) == 1
    assert log_loss([0.0, 0.0], [0, 1]) == pytest.approx(np.log(2))


def test_published_shape_of_the_transformer():
    net = Detector("B2", 68).net
    # tokenizer 2*68*192, class token 192, per block 4 linear maps of attention, two of the
    # feed-forward part and the norms (none before the first attention), then norm and head
    attention, d, h = 4 * (192 * 192 + 192), 192, 256
    feed = d * 2 * h + 2 * h + h * d + d
    want = 2 * 68 * d + d + 3 * (attention + feed + 2 * d) + 2 * 2 * d + 2 * d + d + 1
    assert sum(p.numel() for p in net.parameters()) == want
    assert [b.norm1.__class__.__name__ for b in net.blocks] == ["Identity", "LayerNorm", "LayerNorm"]
    assert (net.blocks[0].attention.drop.p, net.blocks[0].drop.p, net.blocks[0].attention.heads) == (0.2, 0.1, 8)
    free = {id(p) for p in net.without_decay()}
    decayed = [n for n, p in net.named_parameters() if id(p) not in free]
    assert all(n.endswith("weight") and "norm" not in n and "." in n for n in decayed) and len(decayed) == 3 * 6 + 1


def test_shape_of_b1():
    sizes = [tuple(p.shape) for p in Detector("B1", 68).net.parameters()]
    assert sizes == [(128, 68), (128,), (64, 128), (64,), (1, 64), (1,)]


@pytest.mark.parametrize("kind", KINDS)
def test_training_repeats_exactly_and_adaptation_leaves_the_old_checkpoint_alone(kind):
    x, y = data()
    seeds = {"init": 1, "batches": 2, "dropout": 3}
    first, log = train(kind, x[:800], y[:800], x[800:], y[800:], seeds, QUICK)
    second, _ = train(kind, x[:800], y[:800], x[800:], y[800:], seeds, QUICK)
    assert (first.logits(x) == second.logits(x)).all() and log["best_epoch"] == int(np.argmin(log["dev_loss"]))
    before = {k: v.copy() for k, v in first.weights().items()}
    make = lambda: adapt(first, x[:300], 1 - y[:300], x[300:600], y[300:600], {"update": 5, "update-dropout": 6}, QUICK)
    new = make()
    assert all((before[k] == v).all() for k, v in first.weights().items())
    assert (new.logits(x) != first.logits(x)).any() and (new.logits(x) == make().logits(x)).all()
    again = Detector.from_weights(kind, 10, new.weights())
    assert (again.logits(x) == new.logits(x)).all()


def test_best_checkpoint_is_kept():
    x, y = data(400)
    d = replace(QUICK, max_epochs=12, patience=2)
    noisy = np.random.default_rng(0).integers(0, 2, 200).astype(np.int8)
    detector, log = train("B1", x[:200], noisy, x[200:], y[200:], {"init": 1, "batches": 2, "dropout": 3}, d)
    assert log_loss(detector.logits(x[200:]), y[200:]) == min(log["dev_loss"])
    assert len(log["dev_loss"]) in (12, log["best_epoch"] + 3)


@pytest.mark.parametrize("kind", KINDS)
def test_attributions_equal_the_library(kind):
    import shap

    x, _ = data(60)
    detector = Detector(kind, 10, 9)
    mine = detector.gradient_shap(x[:12], x[30:50], 77)
    explainer = shap.GradientExplainer(detector.net, detector.tensor(x[30:50]))
    theirs = np.asarray(explainer.shap_values(detector.tensor(x[:12]), nsamples=200, rseed=77)).reshape(12, 10)
    assert np.abs(mine - theirs).max() < 1e-4 * np.abs(theirs).max()


def test_no_dropout_when_scoring():
    detector = Detector("B1", 10, 1)
    x, _ = data(50)
    assert not detector.net.training and (detector.logits(x) == detector.logits(x)).all()
    assert torch.are_deterministic_algorithms_enabled()
