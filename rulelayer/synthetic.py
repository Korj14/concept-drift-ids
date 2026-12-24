"""Made-up streams, for tests and timing only (protocol 5.2, 9, 10). No real traffic is involved.

Traffic is drawn from clusters: several benign services and several attack families, each a normal
cloud in log space. Every stream has one designed change at the boundary, of the kinds that the
real scenarios have. `none` has no change at all.
"""
import numpy as np

from .seeds import generator, order_seed
from .settings import FURTHER, NEW_ATTACKS
from .streams import Stream, Truth

SERVICES = 5  # benign clusters 0-3 are always present; cluster 4 is the new service
KINDS = {
    "none": "nothing changes",
    "service": "a new benign service, close to an attack family, takes 25% of the benign traffic at once",
    "ramp": "the same, rising evenly",
    "variant": "one attack family changes its appearance",
    "family": "an attack family never seen before takes 25% of the attacks",
}
FULL = {"train": 60_000, "dev": 20_000, "pre": 40_000, "post": 80_000, "ramp": 30_000}

# A made-up counterpart of every scenario, for the rehearsal of the whole programme: SYN-SC1, ...
# The number draws another set of rows. SC5 is a stream without any change here, in the shape of the
# real one (11.5): longer, 16 features, whole numbers with many ties.
COUNTERPARTS = {
    "SC1": ("service", 1), "SC2": ("variant", 2), "SC3": ("ramp", 3), "SC4": ("family", 4), "SC5": ("none", 5),
    "SC6": ("ramp", 6), "SC7": ("family", 7), "EC1": ("service", 8), "EC2": ("family", 9),
}  # fmt: skip

SHAPES = {"SC5": {"rows": {"train": 75_500, "dev": 56_500, "pre": 90_000, "post": 353_500, "ramp": 0}, "n_features": 16, "digits": 0}}


def counterpart(role: str, factor: int = 1, version: str = "") -> tuple:
    """`version` as in run.version_of. A further stream is another draw of the same kind."""
    design = role.partition("-")[0]
    kind, draw = COUNTERPARTS[design]
    if role != design:
        draw += 1_000 * (1 + FURTHER[design].index(role))
    shape = {"rows": FULL} | SHAPES.get(design, {})
    shape["rows"] = {k: v // factor for k, v in shape["rows"].items()}
    other = 1 + NEW_ATTACKS[design].index(version[4:]) if version.startswith("new-") else 0
    return make(kind, seed=draw + 100 * (version == "corrected"), other=other, **shape)


def small(factor: int = 10) -> dict:
    return {k: v // factor for k, v in FULL.items()}


def _clusters(n_features, seed64, other=0):
    """Centres in log space. The first features carry the difference, the rest are background.
    `other`: another attack in the place of the new family "c"."""
    rng = generator(seed64)
    base = rng.uniform(1, 6, n_features)
    spread = rng.uniform(0.3, 1.2, n_features)
    lift = lambda pairs: base + sum(size * spread[j] * np.eye(n_features)[j] for j, size in pairs)
    benign = [lift([(j, rng.uniform(-1.5, 1.5)) for j in range(8, n_features)]) for _ in range(SERVICES - 1)]
    attack = {
        "a": lift([(0, 4.5), (1, 3.5), (2, 3.0)]),
        "b": lift([(0, 4.0), (3, 4.0), (4, 3.0)]),
        "b2": lift([(3, 1.0), (4, 3.0), (5, 3.5)]),  # b in its new appearance
        "c": lift([[(5, 3.0), (6, 3.5), (7, 3.0)], [(5, 2.0), (7, 4.0)], [(1, 1.5), (6, 4.0)], [(2, 2.0), (5, 2.5), (6, 2.5)], [(3, 3.0), (7, 3.0)],
                   [(4, 2.0), (6, 3.0)], [(0, 1.5), (7, 3.5)]][other]),
    }
    benign.append(lift([(0, 4.3), (1, 1.5), (2, 1.2), (6, 1.5)]))  # the new service looks like attack a
    return benign, attack, spread


def make(kind: str, rows: dict = FULL, n_features: int = 68, attacks: float = 0.10, seed: int = 0, digits: int = 3, other: int = 0) -> tuple:
    """Returns (Stream, Truth). The scenario name is SYN-<kind>."""
    assert kind in KINDS and n_features >= 9
    name = f"SYN-{kind}"
    benign, attack, spread = _clusters(n_features, order_seed("SYN-clusters") + seed, other)
    rng = generator(order_seed(name) + seed)
    pre, total = rows["pre"], rows["pre"] + rows["post"]
    n = rows["train"] + rows["dev"] + total
    y = (rng.random(n) < attacks).astype(np.int8)
    at = np.arange(n) - rows["train"] - rows["dev"] - pre  # rows since the boundary
    after = at >= 0
    share = np.where(after, 0.25, 0.0)
    if kind == "ramp":
        share = np.where(after, 0.25 * np.clip(at / rows["ramp"], 0, 1), 0.0)
    fresh = rng.random(n) < share

    centre = np.array(benign + list(attack.values()))
    families = {k: len(benign) + i for i, k in enumerate(attack)}
    cluster = rng.integers(0, SERVICES - 1, n)
    hit = y == 1
    cluster[hit] = np.where(rng.random(hit.sum()) < 0.5, families["a"], families["b"])
    if kind in ("service", "ramp"):
        cluster[~hit & fresh] = SERVICES - 1
    if kind == "variant":
        cluster[after & (cluster == families["b"])] = families["b2"]
    if kind == "family":
        cluster[hit & fresh] = families["c"]

    noise = rng.standard_normal((n, n_features))
    noise[:, 1:] = 0.9 * noise[:, 1:] + np.sqrt(0.19) * noise[:, :-1]  # neighbouring features correlate
    z = centre[cluster] + noise * spread
    x = np.round(np.sign(z) * np.expm1(np.abs(z)), digits)
    a, b = rows["train"], rows["train"] + rows["dev"]
    stream = Stream(name, tuple(f"feature {j}" for j in range(n_features)), x[:a], y[:a], x[a:b], y[a:b], x[b:], y[b:])
    return stream, Truth(pre, y[b:], cluster[b:].astype(np.int8))
