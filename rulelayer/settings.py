"""Every number of the study protocol that the code needs, in one place.

Section numbers refer to docs/study-protocol.md, version 1.4. Nothing here is tuned.
Choices the protocol leaves open are marked "Stage 3" and recorded in docs/decision-log.md.
"""
from dataclasses import dataclass, replace

BENIGN, ATTACK = 0, 1


@dataclass(frozen=True)
class Design:
    """Settings of one configuration. The defaults are the primary configuration."""

    # time (5.2, 5.4)
    latency: int = 5_000
    generation_rows: int = 10_000
    validation_rows: int = 10_000
    cap: int = 4
    lag_rows: int = 10_000  # M-lag

    # neural adaptation (5.2)
    adwin_delta: float = 0.002
    adwin_clock: int = 32
    cooldown_min: int = 1_000
    follow_up_rows: int = 10_000  # follow-up at t + latency + this; not moved by the horizon factor (Stage 3)
    replay_rows: int = 10_000
    anchor_rows: int = 10_000
    min_matured: int = 2_000
    update_steps: int = 500
    replay_batch: int = 128
    anchor_batch: int = 128

    # detector training (5.1)
    detector: str = "B1"
    batch_size: int = 512
    max_epochs: int = 50
    patience: int = 5

    # distillation (5.1)
    shap_explained: int = 1_000
    shap_background: int = 100
    top_features: int = 12
    tree_depth: int = 4
    tree_min_leaf: int = 50

    # gate (5.4)
    min_cover: int = 25
    bar_attack: float = 0.80
    bar_benign: float = 0.98
    bar_fidelity: float = 0.90
    max_conditions: int = 4

    # lifecycle (5.6)
    same_rule: float = 0.95
    related_rule: float = 0.50
    contained: float = 0.95
    retire_after: int = 2

    # fusion (5.1)
    lam: float = 0.5

    # factors (6)
    provenance: str = "P1"  # P1, P1o (P1 without fidelity), P2 (labels)
    accept_all: bool = False

    # outcomes (7)
    window: int = 5_000

    def __post_init__(self):
        assert self.provenance in ("P1", "P1o", "P2")
        assert self.detector in ("B1", "B2", "B2-fallback")

    @property
    def cooldown(self) -> int:
        return max(self.latency, self.cooldown_min)

    @property
    def follow_up(self) -> int:
        return self.latency + self.follow_up_rows

    @property
    def uses_fidelity(self) -> bool:
        return self.provenance == "P1"

    def bar(self, cls: int) -> float:
        return self.bar_attack if cls == ATTACK else self.bar_benign


PRIMARY = Design()

# ---------------------------------------------------------------- detectors (5.1, 6)
OPTIMISER = {  # training rate, weight decay, adaptation rate
    "B1": (1e-3, 1e-4, 3e-4),
    "B2": (1e-4, 1e-5, 3e-5),
    "B2-fallback": (1e-3, 1e-4, 3e-4),  # Stage 3: those of B1
}
CLIP = 10.0

# ---------------------------------------------------------------- operator groups and arms (3, 4)
GROUPS = ("add", "wd", "re", "cr")
ALL_GROUPS = frozenset(GROUPS)
COALITIONS = tuple(
    frozenset(g for i, g in enumerate(GROUPS) if mask >> i & 1) for mask in range(16)
)


def coalition_name(groups) -> str:
    """Name of the arm in which `groups` are switched on. None on is F, all on is M-drift."""
    groups = frozenset(groups)
    if not groups:
        return "F"
    if groups == ALL_GROUPS:
        return "M-drift"
    return "K-" + "+".join(g for g in GROUPS if g in groups)


KNOCKOUTS = tuple(coalition_name(c) for c in COALITIONS if 0 < len(c) < 4)
CORE_ARMS = ("N", "F", "M-drift", "M-per", "M-lag", "M-lf", "M-reb") + KNOCKOUTS
CONFIRMATORY_ARMS = ("N", "F", "M-drift", "M-per") + KNOCKOUTS  # 8.6


@dataclass(frozen=True)
class Module:
    """One factor level of section 6: what differs from the primary configuration, and which arms run."""

    name: str
    changes: dict
    arms: tuple
    new_phase_a: bool
    seeds: int | None  # first n seeds of the block; None = all seeds


MODULES = {
    m.name: m
    for m in (
        Module("core", {}, CORE_ARMS, True, None),
        Module("lambda-0.7", {"lam": 0.7}, ("F", "M-drift", "M-per"), False, None),
        Module("lambda-0.9", {"lam": 0.9}, ("F", "M-drift", "M-per"), False, None),
        Module("provenance-P1o", {"provenance": "P1o"}, ("F", "M-drift", "M-per"), False, 10),
        Module("provenance-P2", {"provenance": "P2"}, ("F", "M-drift", "M-per"), False, 10),
        Module("accept-all", {"accept_all": True}, ("M-drift", "M-per"), False, 10),
        Module("latency-0", {"latency": 0}, ("N", "F", "M-drift", "M-per"), True, 10),
        Module("latency-10000", {"latency": 10_000}, ("N", "F", "M-drift", "M-per"), True, 10),
        Module(
            "horizon-5000",
            {"generation_rows": 5_000, "validation_rows": 5_000},
            ("M-drift", "M-per"),
            False,
            10,
        ),
        Module(
            "horizon-15000",
            {"generation_rows": 15_000, "validation_rows": 15_000},
            ("M-drift", "M-per"),
            False,
            10,
        ),
        Module("detector-B2", {"detector": "B2"}, ("N", "F", "M-drift", "M-per"), True, 10),
    )
}


# ---------------------------------------------------------------- scenarios (5.5, 10.1, 11)
@dataclass(frozen=True)
class Scenario:
    name: str
    first_seed: int
    cap: int = 4
    pooled: bool = True  # in the primary synthesis (8.4)
    seeds: int = 120
    of: str = ""  # a further stream (11.7): the scenario whose design it repeats


# Further streams (11.7). SC6 and SC7: the eight recorded days that they do not use. SC5: eight more
# samples of the same recorded hours. SC1 to SC4 have none: their dataset has too few rows.
DAYS = {"wed14": "Wednesday-14-02-2018", "thu15": "Thursday-15-02-2018", "fri16": "Friday-16-02-2018", "tue20": "Tuesday-20-02-2018",
        "wed21": "Wednesday-21-02-2018", "wed28": "Wednesday-28-02-2018", "thu01": "Thursday-01-03-2018", "fri02": "Friday-02-03-2018"}  # fmt: skip
SAMPLES = tuple(f"s{k}" for k in range(1, 9))
FURTHER = {"SC5": tuple(f"SC5-{s}" for s in SAMPLES), "SC6": tuple(f"SC6-{d}" for d in DAYS), "SC7": tuple(f"SC7-{d}" for d in DAYS)}
FURTHER_SEEDS = 5
FEWEST_STREAMS = 6  # of the eight; with fewer there is no interval over streams
# Other attacks in the place of the new one (11.8): every family of the dataset that no scenario uses and
# that has at least 2,000 clean rows
NEW_ATTACKS = {
    "SC4": ("ssh-patator", "slowloris", "slowhttptest"),
    "SC7": ("goldeneye", "slowloris", "hoic", "loic-udp", "botnet", "portscan"),
}

SCENARIOS = {
    s.name: s
    for s in (
        Scenario("SC1", 1000, pooled=False),
        Scenario("SC2", 2000),
        Scenario("SC3", 3000),
        Scenario("SC4", 4000),
        Scenario("SC5", 5000, cap=12),
        Scenario("SC6", 6000),
        Scenario("SC7", 7000),
        Scenario("EC1", 8000, pooled=False, seeds=40),
        Scenario("EC2", 9000, pooled=False, seeds=40),
        *(
            Scenario(name, 1000 * int(s[2]) + 200 + 10 * k, cap=12 if s == "SC5" else 4, pooled=False, seeds=FURTHER_SEEDS, of=s)
            for s, names in FURTHER.items() for k, name in enumerate(names, 1)
        ),
    )
}
FIRST_SEEDS = 40  # n0 (8.5)
MAX_SEEDS = 120  # n_max (8.5); Stage 4 may lower it, never below 40
REFERENCE_SEEDS = 10  # ARF, factor modules, other new attacks; the corrected data have FIRST_SEEDS


def design_for(scenario: str, module: str = "core") -> Design:
    cap = SCENARIOS[scenario].cap if scenario in SCENARIOS else PRIMARY.cap
    return replace(PRIMARY, cap=cap, **MODULES[module].changes)


# ---------------------------------------------------------------- analysis (8)
ALPHA = 0.05
MARGIN_MCC = 0.03
MARGIN_MCSC = 0.05
FLIPS = 100_000
TRIM = 0.20
BOOTSTRAP = 10_000  # Stage 3: draws for the joint region of RQ4
