"""Preprocessing, the detectors, their training, threshold and adaptation (protocol 5.1, 5.2, 6)."""
import copy
import math
import os
from dataclasses import dataclass

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")  # needed for repeatable runs on the GPU

import numpy as np
import torch
from scipy.special import expit
from torch import nn
from torch.nn import functional as nnf

from .seeds import generator
from .settings import CLIP, OPTIMISER, Design

torch.use_deterministic_algorithms(True)
torch.set_num_threads(1)  # several runs share the machine; one thread each also makes a run repeatable


# ------------------------------------------------------------------ preprocessing
@dataclass(frozen=True)
class Preprocessor:
    mean: np.ndarray
    std: np.ndarray  # 0 marks a feature that is constant in training

    @staticmethod
    def squeeze(x):
        x = np.asarray(x, np.float64)
        return np.sign(x) * np.log1p(np.abs(x))

    @classmethod
    def fit(cls, train_x):
        z = cls.squeeze(train_x)
        constant = z.min(axis=0) == z.max(axis=0)
        return cls(z.mean(axis=0), np.where(constant, 0.0, z.std(axis=0)))

    def __call__(self, x) -> np.ndarray:
        z = (self.squeeze(x) - self.mean) / np.where(self.std > 0, self.std, 1.0)
        return np.where(self.std > 0, np.clip(z, -CLIP, CLIP), 0.0).astype(np.float32)

    def original(self, j: int, bound: float) -> float:
        """A bound on preprocessed feature j in the unit of the raw data."""
        v = bound * self.std[j] + self.mean[j]
        return float(np.sign(v) * np.expm1(abs(v)))


# ------------------------------------------------------------------ networks
def _mlp(n):
    return nn.Sequential(
        nn.Linear(n, 128), nn.ReLU(), nn.Dropout(0.10),
        nn.Linear(128, 64), nn.ReLU(), nn.Dropout(0.10),
        nn.Linear(64, 1),
    )  # fmt: skip


class _Attention(nn.Module):
    def __init__(self, d, heads, dropout):
        super().__init__()
        self.q, self.k, self.v, self.out = (nn.Linear(d, d) for _ in range(4))
        for layer in (self.q, self.k, self.v, self.out):
            nn.init.zeros_(layer.bias)
        self.heads, self.drop = heads, nn.Dropout(dropout)

    def forward(self, query, x):
        split = lambda z: z.view(z.shape[0], z.shape[1], self.heads, -1).transpose(1, 2)
        q, k, v = split(self.q(query)), split(self.k(x)), split(self.v(x))
        weights = self.drop(torch.softmax(q @ k.transpose(2, 3) / math.sqrt(q.shape[-1]), dim=-1))
        return self.out((weights @ v).transpose(1, 2).flatten(2))


class _Block(nn.Module):
    def __init__(self, d, heads, hidden, first):
        super().__init__()
        self.norm1 = nn.Identity() if first else nn.LayerNorm(d)  # as published: none in the first block
        self.attention = _Attention(d, heads, 0.2)
        self.norm2 = nn.LayerNorm(d)
        self.wide, self.drop, self.narrow = nn.Linear(d, 2 * hidden), nn.Dropout(0.1), nn.Linear(hidden, d)

    def forward(self, x, last=False):
        z = self.norm1(x)
        kept = slice(0, 1) if last else slice(None)  # the last block needs only the class token
        x = x[:, kept] + self.attention(z[:, kept], z)
        a, b = self.wide(self.norm2(x)).chunk(2, dim=-1)
        return x + self.narrow(self.drop(a * torch.relu(b)))  # ReGLU


class FTTransformer(nn.Module):
    """Gorishniy et al. 2021, published default: 3 blocks, 192, 8 heads, factor 4/3."""

    def __init__(self, n, d=192, heads=8, blocks=3):
        super().__init__()
        limit = 1 / math.sqrt(d)
        self.weight, self.bias, self.token = (
            nn.Parameter(torch.empty(*shape).uniform_(-limit, limit)) for shape in ((n, d), (n, d), (1, d))
        )
        self.blocks = nn.ModuleList(_Block(d, heads, int(d * 4 / 3), i == 0) for i in range(blocks))
        self.norm, self.head = nn.LayerNorm(d), nn.Linear(d, 1)

    def forward(self, x):
        z = torch.cat([self.token.expand(len(x), 1, -1), x[:, :, None] * self.weight + self.bias], dim=1)
        for i, block in enumerate(self.blocks):
            z = block(z, last=i == len(self.blocks) - 1)
        return self.head(torch.relu(self.norm(z[:, 0])))

    def without_decay(self):
        """As published: no weight decay for the tokens, the norms and the biases."""
        norms = {p for m in self.modules() if isinstance(m, nn.LayerNorm) for p in m.parameters()}
        return [
            p for name, p in self.named_parameters()
            if p in norms or name.endswith("bias") or name in ("weight", "token")
        ]  # fmt: skip


class _Residual(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.body = nn.Sequential(
            nn.BatchNorm1d(width), nn.Linear(width, width), nn.ReLU(), nn.Dropout(0.10), nn.Linear(width, width)
        )

    def forward(self, x):
        return x + self.body(x)


def _residual_mlp(n, width=256):
    return nn.Sequential(
        nn.Linear(n, width), *(_Residual(width) for _ in range(3)), nn.BatchNorm1d(width), nn.ReLU(), nn.Linear(width, 1)
    )


NETWORKS = {"B1": _mlp, "B2": FTTransformer, "B2-fallback": _residual_mlp}


# ------------------------------------------------------------------ the detector
def probability(logit):
    return expit(np.asarray(logit, np.float64))


class Detector:
    """One checkpoint. It is never changed after it has been made."""

    def __init__(self, kind: str, n_features: int, seed64: int = 0):
        torch.manual_seed(seed64)
        self.kind, self.n = kind, n_features
        self.device = "cuda" if kind != "B1" and torch.cuda.is_available() else "cpu"
        self.net = NETWORKS[kind](n_features).to(self.device).eval()

    def tensor(self, x):
        return torch.tensor(np.asarray(x), dtype=torch.float32, device=self.device)  # always a copy

    def logits(self, x) -> np.ndarray:
        block = 8192 if self.device == "cpu" else 1024
        with torch.no_grad():
            parts = [self.net(self.tensor(x[i : i + block]))[:, 0].cpu().numpy() for i in range(0, len(x), block)]
        return np.concatenate(parts) if parts else np.empty(0, np.float32)

    def decisions(self, x, tau: float) -> np.ndarray:
        return (probability(self.logits(x)) >= tau).astype(np.int8)

    def gradient_shap(self, explained, background, seed: int, samples: int = 200) -> np.ndarray:
        """SHAP values of the logit, rows x features: GradientExplainer with its default 200 samples.

        The library computes one explained row at a time, which takes 30 s here. This is the same
        computation in large batches, with the same random draws in the same order. The tests
        compare the two.
        """
        rng, n = np.random.RandomState(seed), len(explained)
        draws = [(rng.choice(len(background)), rng.uniform()) for _ in range(n * samples)]
        rows = np.array([d[0] for d in draws])
        weight = np.array([d[1] for d in draws], np.float32)
        x, base = self.tensor(explained), self.tensor(background)
        parts, step = [], 80 if self.device == "cpu" else 5  # explained rows per batch
        for i in range(0, n, step):
            m = min(step, n - i)
            take = slice(i * samples, (i + m) * samples)
            here = x[i : i + m].repeat_interleave(samples, dim=0)
            there, w = base[torch.as_tensor(rows[take])], self.tensor(weight[take])[:, None]
            point = (w * here + (1 - w) * there).requires_grad_()
            gradient = torch.autograd.grad(self.net(point).sum(), point)[0]
            product = (gradient * (here - there)).cpu().numpy().astype(np.float64)
            parts.append(product.reshape(m, samples, self.n).mean(axis=1))
        return np.concatenate(parts)

    def weights(self) -> dict:
        return {k: v.detach().cpu().numpy() for k, v in self.net.state_dict().items()}

    @classmethod
    def from_weights(cls, kind, n_features, weights):
        new = cls(kind, n_features)
        new.net.load_state_dict({k: torch.as_tensor(v) for k, v in weights.items()})
        return new

    def _optimiser(self, rate, decay):
        free = self.net.without_decay() if hasattr(self.net, "without_decay") else []
        ids = {id(p) for p in free}
        rest = [p for p in self.net.parameters() if id(p) not in ids]
        groups = [{"params": rest, "weight_decay": decay}] + ([{"params": free, "weight_decay": 0.0}] if free else [])
        return torch.optim.AdamW(groups, lr=rate)

    def _step(self, optimiser, x, y):
        optimiser.zero_grad(set_to_none=True)
        nnf.binary_cross_entropy_with_logits(self.net(x)[:, 0], y).backward()
        optimiser.step()


def train(kind, x, y, dev_x, dev_y, seeds: dict, d: Design):
    """Training (5.1). `seeds`: init, batches, dropout. Returns the detector and its history."""
    detector = Detector(kind, x.shape[1], seeds["init"])
    rate, decay, _ = OPTIMISER[kind]
    optimiser, order = detector._optimiser(rate, decay), generator(seeds["batches"])
    torch.manual_seed(seeds["dropout"])
    tx, ty = detector.tensor(x), detector.tensor(y)
    best, best_state, losses = math.inf, None, []
    for epoch in range(d.max_epochs):
        detector.net.train()
        rows = torch.as_tensor(order.permutation(len(x)), device=detector.device)
        for i in range(0, len(x), d.batch_size):
            pick = rows[i : i + d.batch_size]
            detector._step(optimiser, tx[pick], ty[pick])
        detector.net.eval()
        losses.append(log_loss(detector.logits(dev_x), dev_y))
        if losses[-1] < best:
            best, best_state, best_epoch = losses[-1], copy.deepcopy(detector.net.state_dict()), epoch
        elif epoch - best_epoch >= d.patience:
            break
    detector.net.load_state_dict(best_state)
    return detector, {"dev_loss": losses, "best_epoch": best_epoch}


def log_loss(logit, y) -> float:
    z = np.where(np.asarray(y) == 1, -1.0, 1.0) * np.asarray(logit, np.float64)
    return float(np.logaddexp(0, z).mean())


def adapt(old: Detector, replay_x, replay_y, anchor_x, anchor_y, seeds: dict, d: Design) -> Detector:
    """One update (5.2). `seeds`: update, update-dropout. The old checkpoint stays as it is."""
    new = copy.copy(old)
    new.net = copy.deepcopy(old.net)
    _, decay, rate = OPTIMISER[old.kind]
    optimiser, rng = new._optimiser(rate, decay), generator(seeds["update"])
    torch.manual_seed(seeds["update-dropout"])
    a = rng.integers(0, len(replay_x), (d.update_steps, d.replay_batch))
    b = rng.integers(0, len(anchor_x), (d.update_steps, d.anchor_batch))
    rx, ry, ax, ay = (new.tensor(v) for v in (replay_x, replay_y, anchor_x, anchor_y))
    a, b = (torch.as_tensor(v, device=new.device) for v in (a, b))
    new.net.train()
    for i in range(d.update_steps):
        new._step(optimiser, torch.cat([rx[a[i]], ax[b[i]]]), torch.cat([ry[a[i]], ay[b[i]]]))
    new.net.eval()
    return new


# ------------------------------------------------------------------ threshold
def mcc(tp, fp, fn, tn):
    """MCC from counts; 0 when only one class is predicted or true."""
    tp, fp, fn, tn = (np.asarray(v, np.float64) for v in (tp, fp, fn, tn))
    root = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return np.where(root > 0, (tp * tn - fp * fn) / np.where(root > 0, root, 1), 0.0)


GRID = np.arange(1, 100) / 100


def choose_threshold(score, y, grid=GRID) -> float:
    """The grid value with the highest MCC. Ties: nearest to 0.5, then the lower one (5.1)."""
    score, y = np.asarray(score, np.float64), np.asarray(y)
    hits, false = np.sort(score[y == 1]), np.sort(score[y == 0])
    tp = len(hits) - np.searchsorted(hits, grid, "left")  # score >= threshold
    fp = len(false) - np.searchsorted(false, grid, "left")
    value = mcc(tp, fp, len(hits) - tp, len(false) - fp)
    best = np.flatnonzero(value == value.max())
    return float(grid[min(best, key=lambda i: (abs(int(i) - 49), i))])
