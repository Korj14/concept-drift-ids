"""Named random streams (protocol 5.2, 5.5, 11.1).

A seed is the first 64 bits, read big-endian, of the SHA-256 of "v2:<scenario>:<seed>:<stream>".
The names below are the complete list and are frozen with the code. A name that is used at an
opportunity or an update contains its clock, and never the name of an arm: two arms that open at
the same clock therefore see the same evidence.
"""
import hashlib

import numpy as np

STREAMS = {
    "init": "initial weights of the detector",
    "batches": "order of the training rows in every epoch",
    "dropout": "dropout during training",
    "anchor": "the fixed sample of training rows used in every update",
    "update": "rows drawn for the update at clock @t",
    "update-dropout": "dropout during the update at clock @t",
    "r0-attribution": "rows explained, background rows and SHAP draws for the initial rules",
    "r0-tree": "surrogate tree of the initial rules",
    "r0-information": "mutual information for the initial P2 rules",
    "candidate-attribution": "as r0-attribution, at the opportunity @t",
    "candidate-tree": "as r0-tree, at the opportunity @t",
    "candidate-information": "as r0-information, at the opportunity @t",
    "schedule-phase": "first clock of M-per",
    "forest": "the adaptive random forest",
}
CLOCKED = {"update", "update-dropout", "candidate-attribution", "candidate-tree", "candidate-information"}


def _first_64_bits(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("utf-8")).digest()[:8], "big")


def derive(scenario: str, seed: int, stream: str, clock: int | None = None) -> int:
    if stream not in STREAMS:
        raise KeyError(f"unlisted random stream: {stream}")
    if (stream in CLOCKED) != (clock is not None):
        raise ValueError(f"stream {stream}: a clock is {'needed' if stream in CLOCKED else 'not allowed'}")
    name = stream if clock is None else f"{stream}@{clock}"
    return _first_64_bits(f"v2:{scenario}:{seed}:{name}")


def order_seed(scenario: str) -> int:
    """Seed of the fixed order of a constructed scenario (11.1)."""
    return _first_64_bits(f"v2:{scenario}:order")


def generator(seed64: int) -> np.random.Generator:
    return np.random.Generator(np.random.PCG64(seed64))


def seed32(seed64: int) -> int:
    """First 32 of the 64 bits, for libraries that accept no more (scikit-learn, shap)."""
    return seed64 >> 32
