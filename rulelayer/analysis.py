"""The analysis plan (protocol 8): scenario tests, synthesis, secondary estimates.

Input is one table per scenario: table[arm][name] is an array with one value per seed, all arrays in
the same order of seeds. Names are "<metric> <region>", for example "mcc post"; M-drift also has
"maintained" (completed transactions that were opened in the post region) and all maintained arms
have "completed". `outcomes_to_table` makes such a table from the records of the runs.
"""
import numpy as np

from . import stats
from .outcomes import DETECTION, EXPLANATION
from .settings import ALPHA, COALITIONS, CONFIRMATORY_ARMS, FEWEST_STREAMS, GROUPS, MARGIN_MCC, MARGIN_MCSC, coalition_name

FAMILY_A = ("H1", "HR", "H2", "H3", "H5")
FAMILY_B = ("H2m", "H3m")
EQUIVALENCE = {"H3": (MARGIN_MCC, 0.99), "H3m": (MARGIN_MCSC, 0.975)}  # margin, family interval (8.2)
DIRECTIONAL = ("H1", "HR", "H2", "H5", "H2m")
POSITIVE, NEGATIVE, NOT_SHOWN = "positive", "negative", "not shown"
NOT_EVALUABLE, DEGENERATE, VOID, TESTED, TOO_FEW = "not evaluable", "degenerate", "void", "tested", "too few streams"
NO_RULES = "no effective initial rule layer"
NO_MAINTENANCE = "the drift signal did not lead to maintenance"
MAX_EXCLUDED = 0.10  # 8.6

POOLED = ("SC2", "SC3", "SC4", "SC5", "SC6", "SC7")  # 8.4
POOLED_BEFORE = ("SC2", "SC3", "SC4", "SC5")
OLD, SECOND, NATURAL = "CIC-IDS2017", ("SC6", "SC7"), "SC5"


# ------------------------------------------------------------------ from runs to a table
def outcomes_to_table(runs: list, arms=None) -> dict:
    """`runs`: one dict per seed, {arm: outcome of outcomes.evaluate}. An arm that failed in a run is
    absent there. Missing values become NaN; `estimate` leaves them out and counts them. `arms`: arms
    that the table must have, also without any run."""
    scores = {f"{m} {g}": (lambda o, m=m, g=g: o["regions"][g][m]) for g in ("pre", "post") for m in DETECTION + EXPLANATION}
    others = {
        "completed": lambda o: o["lifecycle"]["completed"],
        "maintained": lambda o: o["lifecycle"]["opened_in_post_and_completed"],
        "churn": lambda o: o["churn"]["mean"],
        "compatibility": lambda o: o["compatibility"]["mean"],
        "empty post": lambda o: o["empty_layer"]["post"],
    }
    for g in ("pre", "post"):  # the rows that are unlike every training row (8.3)
        others |= {f"new rows {g}, {m}": (lambda o, m=m, g=g: o["regions"][g].get("new rows", {}).get(m)) for m in ("mcc at the region's share", "mcsc", "rows", "attacks")}
        others |= {f"{m} {g}": (lambda o, m=m, g=g: o["regions"][g].get(m)) for m in ("rows", "attacks")}
    value = lambda run, arm, f: np.nan if arm not in run or (v := f(run[arm])) is None else v
    arms = list(dict.fromkeys([*(arms or ()), *(a for r in runs for a in r)]))
    return {a: {k: np.array([value(r, a, f) for r in runs], np.float64) for k, f in (scores | others).items()} for a in arms}


def outcomes_table_of_forest(runs: list) -> dict:
    """The same for the forest, which has no rules: {"mcc post": values, ...}."""
    return {f"{m} {g}": np.array([np.nan if (v := r["regions"][g][m]) is None else v for r in runs], np.float64)
            for g in ("pre", "post") for m in DETECTION}  # fmt: skip


# ------------------------------------------------------------------ the estimands (8.1)
def _exact(d):
    """Equal results differ by about 1e-17 after a few sums. Such noise must neither break a tie nor
    look like variation, so the value of every seed is rounded far below any real difference."""
    return np.round(np.asarray(d, np.float64), 12) + 0.0


def shapley_values(table, name="mcc post"):
    phi, pairs = stats.shapley({c: table[coalition_name(c)][name] for c in COALITIONS})
    return {g: _exact(v) for g, v in phi.items()}, {k: _exact(v) for k, v in pairs.items()}


def leads(points: dict, group) -> bool:
    """Has this group the largest value? With a tie nobody has (8.1, condition 4)."""
    return all(points[group] > v + 1e-12 for g, v in points.items() if g != group)


def estimands(table) -> dict:
    m = lambda arm, name="mcc post": table[arm][name]
    phi, phi_m = shapley_values(table)[0], shapley_values(table, "mcsc post")[0]
    out = {
        "H1": (m("N") - m("F")) - (m("N", "mcc pre") - m("F", "mcc pre")),
        "HR": m("M-drift") - m("F"),
        "H2": phi["wd"] - phi["add"],
        "H3": m("M-drift") - m("M-per"),
        "H5": m("M-drift") - m("N"),
        "H2m": phi_m["wd"] - phi_m["add"],
        "H3m": m("M-drift", "mcsc post") - m("M-per", "mcsc post"),
    }
    return {h: _exact(d) for h, d in out.items()}


def estimate(d, level=0.95) -> dict:
    """Mean and t-interval, without a test. Seeds without a value are left out and counted."""
    d = _exact(d)
    known = d[~np.isnan(d)]
    out = {"n": len(known), "missing": len(d) - len(known), "mean": None, "sd": None, "se": None, "ci95": None}
    if len(known):
        out["mean"] = float(known.mean())
    if len(known) > 1 and stats.is_constant(known):  # the mean of equal numbers can miss them by 1e-17
        c = float(known[0])
        out |= {"mean": c, "sd": 0.0, "se": 0.0, "ci95": [c, c]}
    elif len(known) > 1:
        mean, se, df = stats.summary(known)
        out |= {"sd": float(known.std(ddof=1)), "se": float(se), "ci95": _pair(stats.interval(mean, se, df, level))}
    return out


def _pair(x):
    return [float(x[0]), float(x[1])]


# ------------------------------------------------------------------ one scenario (8.2)
def blocked(table) -> dict:
    """Hypotheses that cannot be evaluated, with the reason (8.2, degenerate results)."""
    out = {}
    if not len(table["F"]["coverage pre"]):
        return out
    if np.mean(table["F"]["coverage pre"] < 0.01) > 0.5:
        out |= dict.fromkeys(("H1", "H5"), NO_RULES)
    if np.mean(table["M-drift"]["maintained"] == 0) > 0.5:
        out |= dict.fromkeys(("HR", "H2", "H2m", "H3", "H3m"), NO_MAINTENANCE)
    return out


def _direction(value) -> str:
    return POSITIVE if value > 0 else NEGATIVE


def analyse(table, planned: int | None = None) -> dict:
    """All tests of one scenario. `planned` is n_final; the table holds the seeds that count."""
    d = estimands(table)
    n = len(d["H1"])
    planned = planned or n
    void = (planned - n) > MAX_EXCLUDED * planned
    stop = blocked(table)
    results = {h: _one(h, d[h], stop.get(h)) for h in d}
    if not void:
        for family in (FAMILY_A, FAMILY_B):
            for h, decided in stats.holm({h: results[h]["p"] for h in family}, ALPHA).items():
                results[h]["holm"] = decided
                (_classify_equivalence if h in EQUIVALENCE else _classify_direction)(h, d[h], results[h])
    else:
        for r in results.values():
            r |= {"status": VOID, "outcome": None, "p": None}
            _no_test(r)
    phi, pairs = shapley_values(table)
    out = {
        "n": n, "planned": planned, "excluded": planned - n, "void": void, "blocked": stop, "hypotheses": results,
        "attribution": _attribution(table, results, phi, void),
        "interactions": {"+".join(k): estimate(v) for k, v in pairs.items()},
        "gains": {a: {m: estimate(table[a][f"{m} post"] - table["F"][f"{m} post"]) for m in ("mcc", "mcsc")} for a in ("M-drift", "M-per")},
    }  # fmt: skip
    out["pattern"] = None if void else pattern(results)
    return out


def _one(h, d, reason) -> dict:
    out = {"status": TESTED, "reason": reason, **estimate(d)}
    if not len(d):  # no usable seed at all: the scenario is void (8.6)
        return out | {"p": None, "trimmed": None, "sign_flip_p": None}
    margin = EQUIVALENCE[h][0] if h in EQUIVALENCE else None
    if stats.is_constant(d):
        c = float(d[0])
        rejects = abs(c) < margin if margin else c != 0
        out |= {"p": float(not rejects), "status": DEGENERATE, "constant": c, "trimmed": None, "sign_flip_p": None}
    else:
        part = stats.summary(d)
        out["p"] = float(stats.tost_p(*part, margin) if margin else stats.two_sided_p(*part))
        mean, se, df = stats.trimmed_summary(d)
        p = stats.tost_p(mean, se, df, margin) if margin else stats.two_sided_p(mean, se, df)
        out["trimmed"] = {"mean": float(mean), "ci95": _pair(stats.interval(mean, se, df, 0.95)), "p": float(p)}
        out["sign_flip_p"] = stats.sign_flip_p(d, margin)
    if reason:  # takes precedence over degenerate; the estimate stays, the test does not
        out |= {"status": NOT_EVALUABLE, "p": 1.0}
        _no_test(out)
    return out


def _no_test(r):
    r["sign_flip_p"] = None
    if r["trimmed"]:
        r["trimmed"]["p"] = None


def _classify_direction(h, d, r):
    if r["status"] == NOT_EVALUABLE:
        r["outcome"] = None
        return
    r["outcome"] = _direction(r["mean"]) if r["holm"]["rejected"] else NOT_SHOWN
    if r["status"] == TESTED:
        level = 1 - r["holm"]["level"]
        r["test_interval"] = {"level": level, "ends": _pair(stats.interval(*stats.summary(d), level))}


def _classify_equivalence(h, d, r):
    """The four outcomes of H3 and H3m in their order of precedence, and the label on seeds."""
    if r["status"] == NOT_EVALUABLE:
        r["outcome"] = None
        return
    margin, family = EQUIVALENCE[h]
    if r["status"] == DEGENERATE:
        low = high = r["constant"]
    else:
        part, level = stats.summary(d), 1 - 2 * r["holm"]["level"]
        low, high = stats.interval(*part, family)
        r["test_interval"] = {"level": level, "ends": _pair(stats.interval(*part, level))}
    r["family_interval"] = {"level": family, "ends": [float(low), float(high)]}
    apart = low > 0 or high < 0
    if r["holm"]["rejected"]:
        r["outcome"], r["small_difference"] = "equivalent", apart
        strange = stats.outliers(d, margin)
        shaky = r["status"] == TESTED and r["trimmed"]["p"] > r["holm"]["level"]
        r["seed_dependent"] = {"label": bool(strange or shaky), "outliers": strange, "trimmed_test_fails": bool(shaky)}
        r["unseen_share"] = stats.unseen_share(len(d))
    else:
        r["outcome"] = ("superior" if low > 0 else "inferior") if apart else "inconclusive"


def _attribution(table, results, phi, void) -> dict:
    """Shapley values and the four conditions of a dominance claim in one scenario (8.1)."""
    gain = table["M-drift"]["mcc post"] - table["F"]["mcc post"]
    lone = {g: table[coalition_name({g})]["mcc post"] - table["F"]["mcc post"] for g in GROUPS}
    full = {g: table["M-drift"]["mcc post"] - table[coalition_name(set(GROUPS) - {g})]["mcc post"] for g in GROUPS}
    out = {
        "shapley": {g: estimate(phi[g]) for g in GROUPS},
        "single": {g: estimate(lone[g]) for g in GROUPS},
        "in_full_context": {g: estimate(full[g]) for g in GROUPS},
        "wd_minus_add_alone": estimate(lone["wd"] - lone["add"]),
        "above_half": {g: estimate(phi[g] - gain / 2) for g in ("wd", "add")},
        "leader": None, "dominance": None, "most": False,
    }  # fmt: skip
    if void or results["H2"]["outcome"] in (None, NOT_SHOWN):
        return out
    lead, sign = ("wd", 1) if results["H2"]["outcome"] == POSITIVE else ("add", -1)
    largest = leads({g: out["shapley"][g]["mean"] for g in GROUPS}, lead)
    contrast = sign * out["wd_minus_add_alone"]["mean"] > 0
    recovered = results["HR"]["outcome"] == POSITIVE
    out["leader"] = lead
    out["conditions"] = {"recovery": recovered, "credit": True, "single_group": contrast, "largest": largest}
    out["dominance"] = recovered and contrast and largest
    ends = out["above_half"][lead]["ci95"]
    out["most"] = bool(out["dominance"] and ends and ends[0] > 0)
    return out


def pattern(results) -> str | None:
    """Core pattern of 8.7 for one scenario; None if H1 or HR is not evaluable."""
    h1, hr, h5 = (results[h]["outcome"] for h in ("H1", "HR", "H5"))
    if h1 is None or hr is None:
        return None
    if h1 != POSITIVE:
        return "C"
    return {POSITIVE: "B" if h5 == NEGATIVE else "A", NOT_SHOWN: "D", NEGATIVE: "E"}[hr]


# ------------------------------------------------------------------ further streams (11.7), all scenarios (8.2)
def further(tables: dict) -> dict:
    """The further streams of one scenario. `tables`: {stream: table of its usable seeds, or nothing}.
    The unit is the stream: every interval is a t-interval over the means of the streams, so it covers
    the draw of the traffic and the seeds together. Estimation; no test."""
    full = {s: t for s, t in tables.items() if t}
    out = {"planned": len(tables), "streams": list(full), "without a usable run": [s for s in tables if s not in full], "blocked": {}, "hypotheses": {}, "gains": {}}
    out["seeds"] = {s: len(t["F"]["mcc post"]) for s, t in full.items()}
    if not full:
        return out
    every = {a: {k: np.concatenate([t[a][k] for t in full.values()]) for k in full[next(iter(full))][a]} for a in CONFIRMATORY_ARMS}
    out["blocked"] = stop = blocked(every)
    each = {s: estimands(t) for s, t in full.items()}
    for h in FAMILY_A + FAMILY_B:
        means = {s: float(np.mean(d[h])) for s, d in each.items()}
        r = estimate(list(means.values()))
        r["ci90"] = estimate(list(means.values()), 0.90)["ci95"]
        r["status"] = NOT_EVALUABLE if h in stop else TOO_FEW if len(full) < FEWEST_STREAMS else TESTED
        r["by_stream"] = means
        inner = [float(np.var(d[h], ddof=1)) for d in each.values() if len(d[h]) > 1]
        if inner and len(means) > 1:  # the spread of the means, less what the seeds alone put into it
            noise = np.mean(inner) * np.mean([1 / len(d[h]) for d in each.values()])
            r["sd between seeds"] = float(np.sqrt(np.mean(inner)))
            r["sd between streams"] = float(np.sqrt(max(0.0, np.var(list(means.values()), ddof=1) - noise)))
        out["hypotheses"][h] = r
    # the division among the operator groups there; the streams confirm HR and H2, not the rule of dominance (8.7)
    phi = {s: shapley_values(t)[0] for s, t in full.items()}
    over = lambda f: estimate([float(np.mean(f(s, t["M-drift"]["mcc post"] - t["F"]["mcc post"]))) for s, t in full.items()])
    out["attribution"] = {
        "shapley": {g: over(lambda s, _, g=g: phi[s][g]) for g in GROUPS},
        "above_half": {g: over(lambda s, gain, g=g: phi[s][g] - gain / 2) for g in ("wd", "add")},
    }
    for a in ("M-drift", "M-per"):
        gain = lambda t, m, a=a: float(np.mean(_exact(t[a][f"{m} post"] - t["F"][f"{m} post"])))
        out["gains"][a] = {m: estimate([gain(t, m) for t in full.values()]) for m in ("mcc", "mcsc")}
    return out


def gained(gains: dict, h: str) -> bool:
    """Did maintenance gain something, in the measure of H3 or H3m (8.4, condition 4)?"""
    metric = "mcc" if h == "H3" else "mcsc"
    return any((ends := gains[a][metric]["ci95"]) and ends[0] > 0 for a in ("M-drift", "M-per"))


def other_question(tests: dict, h: str) -> str | None:
    """Why the further streams of a scenario cannot confirm this result, whatever their values: the comparison
    is another one there than on the scenario's own stream, or none about maintained rules (8.2, 11.7)."""
    own, there = (tuple(x.get("blocked", {}).values()) for x in (tests, tests.get("further", {})))
    if h in ("HR", "H2", "H2m") and (NO_RULES in own) != (NO_RULES in there):
        return f"{'there' if NO_RULES in there else 'on its own stream'} the comparison is not with frozen rules, but with a detector with almost no initial rules"
    if h == "H5" and (NO_MAINTENANCE in own or NO_MAINTENANCE in there):
        both = NO_MAINTENANCE in own and NO_MAINTENANCE in there
        return f"{'on all of them' if both else 'there' if NO_MAINTENANCE in there else 'on its own stream'} the rules were mostly not maintained"
    return None


def confirmed(tests: dict, h: str, outcome) -> bool:
    """Do the further streams of a scenario agree with an outcome of its own test (11.7)?"""
    found = tests.get("further", {})
    r = found.get("hypotheses", {}).get(h)
    if not r or r["status"] != TESTED or other_question(tests, h):
        return False
    if outcome == "equivalent":  # not if nothing varies, and not if maintenance gained nothing there
        margin = EQUIVALENCE[h][0]
        return bool(r["se"]) and -margin < r["ci90"][0] and r["ci90"][1] < margin and gained(found["gains"], h)
    return r["ci95"][0] > 0 if outcome in (POSITIVE, "superior") else r["ci95"][1] < 0


def reversed_by_further(tests: dict, h: str, outcome) -> bool:
    """Do the further streams point the other way, with an interval that leaves out 0 (11.7)?"""
    r = tests.get("further", {}).get("hypotheses", {}).get(h)
    if not r or r["status"] != TESTED or outcome not in (POSITIVE, NEGATIVE, "superior", "inferior"):
        return False
    return r["ci95"][1] < 0 if outcome in (POSITIVE, "superior") else r["ci95"][0] > 0


def across(scenarios: dict, names=None) -> dict:
    """Holm once more, over all confirmatory scenarios: the 30 tests of Family A and the 12 of Family B
    (8.2). It says on which scenarios a result holds with the error rate of the whole study. The number
    of tests is fixed: a hypothesis without a test counts with p = 1."""
    out, names = {}, names or POOLED
    for family in (FAMILY_A, FAMILY_B):
        known = lambda s, h: s in scenarios and scenarios[s]["hypotheses"][h]["p"] is not None
        p = {(s, h): scenarios[s]["hypotheses"][h]["p"] if known(s, h) else 1.0 for s in names for h in family}
        for (s, h), r in stats.holm(p, ALPHA).items():
            out.setdefault(s, {})[h] = {"rejected": r["rejected"], "p_adjusted": r["p_adjusted"]}
    return out


# ------------------------------------------------------------------ across scenarios (8.4)
def _pool(scenarios: dict, names, h, value=None):
    """Scenarios that enter the synthesis of one hypothesis, and those left out with the reason."""
    used, left = {}, {}
    for s in names:
        if s not in scenarios:
            left[s] = "not run"
            continue
        r = scenarios[s]["hypotheses"][h]
        if r["status"] != TESTED:
            left[s] = {"reason": r["status"], "why": r["reason"], "value": r["mean"]}
        else:
            used[s] = r if value is None else value(scenarios[s])
    return used, left


def _combine(used) -> dict | None:
    """The synthesis of some estimates. A scenario in which every seed gives the same value has no
    variance to pool with; it is left out of this synthesis and named, as 8.2 says of a test."""
    varies = {s: r for s, r in used.items() if r["se"]}
    if len(varies) < 3:
        return None  # no synthesis from fewer than three evaluable scenarios
    out = stats.synthesis([r["mean"] for r in varies.values()], [r["se"] for r in varies.values()])
    out = {k: _pair(v) if isinstance(v, tuple) else v for k, v in out.items()}
    return out | {"constant": {s: r["mean"] for s, r in used.items() if s not in varies}}


def _point(used) -> float | None:
    """The pooled estimate; where fewer than three scenarios vary, the plain mean over all of them."""
    pooled = _combine(used)
    return pooled["mean"] if pooled else float(np.mean([r["mean"] for r in used.values()])) if used else None


def _most_agree(values, sign) -> bool:
    """In every pooled scenario, or in all but one when k >= 4."""
    against = sum(v * sign <= 0 for v in values)
    return against == 0 or (len(values) >= 4 and against == 1)


def consistent_direction(used: dict) -> dict:
    """Conditions 1-3 of 8.4 on any set of estimates."""
    pooled = _combine(used)
    out = {"pooled": pooled, "scenarios": list(used), "meets": None, "conditions": None}
    if pooled is None:
        return out
    sign = 1 if pooled["mean"] > 0 else -1
    low, high = pooled["ci95"]
    out["conditions"] = [
        low > 0 or high < 0,
        _most_agree([r["mean"] for r in used.values()], sign),
        not any((r["ci95"][1] if sign > 0 else -r["ci95"][0]) < 0 for r in used.values()),
    ]
    if all(out["conditions"]):
        out["meets"] = POSITIVE if sign > 0 else NEGATIVE
    return out


def synthesise_direction(scenarios, h, names=POOLED) -> dict:
    used, left = _pool(scenarios, names, h)
    out = consistent_direction(used) | {"left_out": left, "wider": {}}
    if out["meets"]:
        own = lambda s: s in scenarios and scenarios[s]["hypotheses"][h].get("outcome") == out["meets"]
        # H5 of a scenario without maintenance is about rules that were not maintained (8.2). It is
        # pooled, but it cannot carry a claim about the maintained hybrid to that scenario's data.
        idle = lambda s: h == "H5" and s in scenarios and NO_MAINTENANCE in scenarios[s]["blocked"].values()
        out["unmaintained"] = [s for s in used if idle(s)]
        holds = lambda s: own(s) and not idle(s) and confirmed(scenarios[s], h, out["meets"])
        out["wider"] = {"second dataset": all(holds(s) for s in SECOND), "natural": holds(NATURAL)}
        out["wider"]["not confirmed"] = [s for s in (*SECOND, NATURAL) if own(s) and not idle(s) and not holds(s)]
        out["wider"]["reversed"] = [s for s in used if reversed_by_further(scenarios[s], h, out["meets"])]
        out["wider"]["same sign only"] = [
            s for s in (*SECOND, NATURAL) if s in used and not own(s) and _direction(used[s]["mean"]) == out["meets"]
        ]
    return out


def synthesise_equivalence(scenarios, h, names=POOLED) -> dict:
    margin, _ = EQUIVALENCE[h]
    used, left = _pool(scenarios, names, h)
    pooled = _combine(used)
    out = {"pooled": pooled, "scenarios": list(used), "left_out": left, "meets": False, "conditions": None, "wider": {}}
    if pooled is None:
        return out
    inside = lambda ends, m: -m < ends[0] and ends[1] < m
    ninety = {s: stats.interval(r["mean"], r["se"], r["n"] - 1, 0.90) for s, r in used.items()}
    out["outside"] = [s for s, r in used.items() if not (abs(r["mean"]) < margin and inside(ninety[s], 2 * margin))]
    out["directional"] = [s for s, r in used.items() if r["outcome"] in ("superior", "inferior")]
    out["conditions"] = [inside(pooled["ci90"], margin), not out["outside"], not out["directional"]]
    out["meets"] = all(out["conditions"])
    metric = "mcc" if h == "H3" else "mcsc"
    gain = lambda s: gained(scenarios[s]["gains"], h)
    same = lambda s: s in used and used[s]["outcome"] == "equivalent"
    out["not_equivalent_alone"] = [s for s in used if not same(s)]
    out["trivial"] = [s for s in used if same(s) and not gain(s)]
    out["seed_dependent"] = [s for s in used if same(s) and used[s]["seed_dependent"]["label"]]
    out["no_gain_anywhere"] = not any(gain(s) for s in used)
    out["losses"] = {a: [s for s in used if (g := scenarios[s]["gains"][a][metric]["ci95"]) and g[1] < 0] for a in ("M-drift", "M-per")}
    out["unseen_share"] = max((used[s]["unseen_share"] for s in used if same(s) and not used[s]["seed_dependent"]["outliers"]), default=None)
    if out["meets"]:
        holds = lambda s: same(s) and gain(s) and confirmed(scenarios[s], h, "equivalent")
        out["wider"] = {"second dataset": all(holds(s) for s in SECOND), "natural": holds(NATURAL)}
        out["wider"]["not confirmed"] = [s for s in (*SECOND, NATURAL) if same(s) and gain(s) and not holds(s)]
    return out


def synthesise_dominance(scenarios, directions, names=POOLED) -> dict:
    """The dominance rule at the synthesis level (8.1). The four shares are given in any case."""
    credit = directions["H2"]["meets"]
    pick = lambda f: _pool(scenarios, names, "H2", f)[0]
    alone = pick(lambda s: s["attribution"]["wd_minus_add_alone"])
    phi = {g: pick(lambda s, g=g: s["attribution"]["shapley"][g]) for g in GROUPS}
    out = {"leader": None, "dominance": False, "most": False, "shapley": {g: _combine(p) for g, p in phi.items()},
           "values": {g: {s: r["mean"] for s, r in p.items()} for g, p in phi.items()}}  # fmt: skip
    if not credit:
        return out
    lead, sign = ("wd", 1) if credit == POSITIVE else ("add", -1)
    # conditions 3 and 4 in one scenario
    fits = lambda s: s in alone and alone[s]["mean"] * sign > 0 and leads({g: phi[g][s]["mean"] for g in GROUPS}, lead)
    single = _point(alone) * sign > 0
    # The four groups are compared over the same scenarios. If a group is constant in one of them, the
    # model cannot pool it there; all four are then compared by their plain means.
    even = all(r["se"] for p in phi.values() for r in p.values())
    points = {g: _combine(p)["mean"] if even else float(np.mean([r["mean"] for r in p.values()])) for g, p in phi.items()}
    largest = leads(points, lead)
    agree = _most_agree([1 if fits(s) else -1 for s in alone], 1)
    recovered = directions["HR"]["meets"] == POSITIVE
    half = _combine(pick(lambda s: s["attribution"]["above_half"][lead]))
    out |= {
        "leader": lead,
        "conditions": {"recovery": recovered, "credit": True, "single_group": bool(single), "largest": bool(largest), "scenarios": bool(agree)},
        "dominance": bool(recovered and single and largest and agree),
        "compared": points, "plain_means": not even, "wd_minus_add_alone": _combine(alone), "above_half": half,
        "does_not_fit": [s for s in alone if not fits(s)],
    }  # fmt: skip
    out["most"] = bool(out["dominance"] and half and half["ci95"][0] > 0)
    # "most" needs its interval above 0 (8.1) in the scenarios that a wider claim speaks about, too (8.4, 4)
    ends = lambda s: scenarios[s]["attribution"]["above_half"][lead]["ci95"]
    carries = lambda s: fits(s) and (not out["most"] or bool(ends(s)) and ends(s)[0] > 0)
    out["wider"] = {"second dataset": all(carries(s) for s in SECOND), "natural": carries(NATURAL)}
    return out


def synthesise(scenarios: dict, names=POOLED) -> dict:
    """The whole synthesis on one set of scenarios: directions, equivalence, dominance, pattern."""
    directions = {h: synthesise_direction(scenarios, h, names) for h in DIRECTIONAL}
    out = {
        "scenarios": [s for s in names if s in scenarios],
        "directions": directions,
        "equivalence": {h: synthesise_equivalence(scenarios, h, names) for h in EQUIVALENCE},
        "dominance": synthesise_dominance(scenarios, directions, names),
    }
    h1, hr, h5 = (directions[h]["meets"] for h in ("H1", "HR", "H5"))
    if h1 is None or hr is None:
        out["pattern"] = None  # heterogeneous or inconclusive
    elif h1 == NEGATIVE:
        out["pattern"] = "C"
    else:
        out["pattern"] = "E" if hr == NEGATIVE else "B" if h5 == NEGATIVE else "A"
    return out


def programme(scenarios: dict) -> dict:
    """The primary synthesis, what is always shown beside it, and the sensitivity syntheses."""
    out = {"primary": synthesise(scenarios), "without the second dataset": synthesise(scenarios, POOLED_BEFORE)}
    out["with SC1"] = synthesise(scenarios, ("SC1",) + POOLED)
    for s in POOLED:
        out[f"without {s}"] = synthesise(scenarios, tuple(x for x in POOLED if x != s))
    return out


def synthesise_over_streams(scenarios: dict, names=POOLED) -> dict:
    """A sensitivity synthesis (8.4): scenarios with further streams enter with the mean over these
    streams and its standard error, which covers the draw of the traffic as well as the seeds."""
    out = {}
    for h in FAMILY_A + FAMILY_B:
        used, left = _pool(scenarios, names, h)
        there = lambda s: scenarios[s].get("further", {}).get("hypotheses", {}).get(h)
        over = {s: r for s in used if (r := there(s)) and r["status"] == TESTED}
        alone = {s: (there(s) or {"status": TOO_FEW})["status"] for s in used if "further" in scenarios[s] and s not in over}
        out[h] = consistent_direction(used | over) | {"left_out": left, "over streams": list(over), "one stream only": alone}
        if h in EQUIVALENCE and (pooled := out[h]["pooled"]):
            margin = EQUIVALENCE[h][0]
            out[h]["within the margin"] = -margin < pooled["ci90"][0] and pooled["ci90"][1] < margin
    return out


def synthesise_rebuild(each: dict, names=POOLED) -> dict:
    """M-drift against M-reb across scenarios (8.3, 8.7). `each`: results of programme.one_scenario."""
    out = {}
    for m in ("mcc", "mcsc", "coverage", "churn", "compatibility"):
        used, left = {}, {}
        for s in names:
            if s not in each:
                left[s] = "not run"
                continue
            r = each[s]["secondary"].get("M-drift - M-reb", {}).get(m) or estimate([])
            why = VOID if each[s]["tests"]["void"] else each[s]["tests"]["blocked"].get("HR")
            if why or not r["se"]:
                left[s] = {"reason": NOT_EVALUABLE if why and why != VOID else why or DEGENERATE, "why": why, "value": r["mean"]}
            else:
                used[s] = r
        out[m] = consistent_direction(used) | {"left_out": left}
    empty = {s: each[s]["secondary"]["M-reb, share of post rows with an empty layer"]["mean"] for s in out["mcc"]["scenarios"]}
    out["empty"] = {"mean": float(np.mean(list(empty.values()))) if empty else None, "scenarios": empty}
    return out


# ------------------------------------------------------------------ secondary estimates (8.3)
SECONDARY = (
    ("N", "F"), ("M-lag", "M-drift"), ("M-lf", "M-drift"), ("M-lf", "M-per"), ("M-drift", "M-reb"), ("M-per", "F"),
    ("M-drift", "F"), ("M-drift", "M-per"), ("M-drift", "N"),
)  # fmt: skip


def secondary(table) -> dict:
    """Estimates with intervals; no test and no claim rests on them."""
    out = {}
    for a, b in SECONDARY:
        if a in table and b in table:
            out[f"{a} - {b}"] = {
                m: estimate(table[a][f"{m} post"] - table[b][f"{m} post"]) for m in ("mcc", "ap", "mcsc", "coverage", "f1", "fpr", "precision", "recall")
            }  # fmt: skip
    if "M-drift - M-reb" in out:
        out["M-drift - M-reb"] |= {m: estimate(table["M-drift"][m] - table["M-reb"][m]) for m in ("churn", "compatibility")}
    if "M-reb" in table:
        out["M-reb, share of post rows with an empty layer"] = estimate(table["M-reb"]["empty post"])
    if "M-drift" in table and "F" in table:
        gain = lambda g: table["M-drift"][f"mcc {g}"] - table["F"][f"mcc {g}"]
        out["M-drift - F, post minus pre"] = {"mcc": estimate(gain("post") - gain("pre"))}
    if all(a in table for a in CONFIRMATORY_ARMS):
        by_ap = {k.replace("mcc", "ap"): v for k, v in _on(table, "ap").items()}
        out["the estimands on PR-AUC"] = {h: estimate(by_ap[h]) for h in ("H1", "HR", "H2", "H3", "H5")}
        for name in ("mcc post", "mcsc post"):
            phi, pair = shapley_values(table, name)
            out[f"Shapley values, {name}"] = {g: estimate(v) for g, v in phi.items()}
            out[f"Shapley interactions, {name}"] = {"+".join(k): estimate(v) for k, v in pair.items()}
        if "new rows post, rows" in table["F"]:
            out["the estimands on rows unlike any training row"] = on_new_rows(table)
        same = table["M-drift"]["completed"] == table["M-per"]["completed"]
        d = estimands(table)
        out["H3 and H3m where both completed equally many"] = {h: estimate(d[h][same]) for h in ("H3", "H3m")}
    return out


def on_new_rows(table) -> dict:
    """The estimands without the rows that equal a training row, times left out (8.3). Such rows can be
    recognised instead of judged; what remains shows whether a result rests on them. MCC is taken at the share
    of attacks of the whole region, because it depends on that share."""
    place = {f"{m} {g}": f"new rows {g}, {name}" for m, name in (("mcc", "mcc at the region's share"), ("mcsc", "mcsc")) for g in ("pre", "post")}
    d = estimands({arm: c | {k: c[v] for k, v in place.items()} for arm, c in table.items()})
    share, t = {}, table["F"]
    for g in ("pre", "post"):
        old, new = {k: t[f"{k} {g}"] for k in ("rows", "attacks")}, {k: t[f"new rows {g}, {k}"] for k in ("rows", "attacks")}
        with np.errstate(invalid="ignore", divide="ignore"):
            share[g] = {
                "all": estimate(new["rows"] / old["rows"]), "attack": estimate(new["attacks"] / old["attacks"]),
                "benign": estimate((new["rows"] - new["attacks"]) / (old["rows"] - old["attacks"])),
            }  # fmt: skip
    return {h: estimate(v) for h, v in d.items()} | {"share of rows": share}


def _on(table, metric):
    """The estimands with another detection metric in place of MCC."""
    swap = {arm: dict(c, **{f"mcc {g}": c[f"{metric} {g}"] for g in ("pre", "post")}) for arm, c in table.items()}
    return estimands(swap)


def against_forest(table, forest) -> dict:
    """N, F and M-drift against the forest (4.1). Both hold the same seeds in the same order."""
    return {
        f"{a} - ARF, {g}": estimate(table[a][f"mcc {g}"] - forest[f"mcc {g}"]) for a in ("N", "F", "M-drift") if a in table for g in ("pre", "post")
    }  # fmt: skip


def factor(level: dict, base: dict) -> dict:
    """One factor level against its reference level (6). Both hold the same seeds in the same order. An
    arm that the factor cannot touch is the same table in both; only its contrasts are of interest."""
    contrasts = {"M-drift - F": ("M-drift", "F"), "M-drift - M-per": ("M-drift", "M-per"), "M-per - F": ("M-per", "F"),
                 "M-drift - N": ("M-drift", "N"), "N - F": ("N", "F")}  # fmt: skip
    out = {}
    for m in ("mcc", "mcsc", "coverage", "ap"):
        key = f"{m} post"
        same = [a for a in level if level[a] is base.get(a)]
        out[m] = {f"{a}, level": estimate(level[a][key]) for a in level if a not in same}
        out[m] |= {f"{a}, level minus reference": estimate(level[a][key] - base[a][key]) for a in level if a in base and a not in same}
        for name, (a, b) in contrasts.items():
            if a in level and b in level and not {a, b} <= set(same):
                here = level[a][key] - level[b][key]
                out[m][f"{name}, level"] = estimate(here)
                if a in base and b in base:  # an arm may have failed in every run of the reference (8.6)
                    out[m][f"{name}, level minus reference"] = estimate(here - (base[a][key] - base[b][key]))
    if "N" in level and "F" in level and level["F"] is not base.get("F"):
        h1 = lambda t: (t["N"]["mcc post"] - t["F"]["mcc post"]) - (t["N"]["mcc pre"] - t["F"]["mcc pre"])
        out["H1"] = {"level": estimate(h1(level))}
        if "N" in base and "F" in base:
            out["H1"]["level minus reference"] = estimate(h1(level) - h1(base))
    return out


def beside_original(level: dict, base: dict) -> dict:
    """All estimands on another version of the stream (the corrected data, 11.5; another new attack, 11.8)
    and, for the same seeds, on the scenario itself."""
    out, there, here = {}, estimands(level), estimands(base)
    for h in there:
        both = ~(np.isnan(there[h]) | np.isnan(here[h]))  # a seed that lacks one of the two leaves both
        a, b, c = (estimate(np.where(both, d, np.nan)) for d in (there[h], here[h], there[h] - here[h]))
        out[h] = {"version": a, "original": b, "difference": c, "sign_differs": None not in (a["mean"], b["mean"]) and a["mean"] * b["mean"] < 0}
    return out


def by_seed(table, seeds) -> dict:
    """The value of every seed, so that distributions can be shown and not only means (11.2)."""
    plain = lambda v: [None if np.isnan(x) else float(x) for x in v]
    keys = [f"{m} {g}" for m in ("mcc", "ap", "mcsc", "coverage", "changed") for g in ("pre", "post")]
    return {
        "seeds": list(seeds),
        "estimands": {h: plain(d) for h, d in estimands(table).items()},
        "arms": {a: {k: plain(c[k]) for k in keys} for a, c in table.items()},
    }


# ------------------------------------------------------------------ RQ4 and RQ5
def trade_off(runs: list, arm: str) -> dict:
    """RQ4: per-window differences of one arm against F over the post region."""
    gain, cover = [], []
    area = []
    for r in runs:
        rows = [(a["rows"], a["mcc"], b["mcc"], a["coverage"], b["coverage"])
                for a, b in zip(r[arm]["windows"], r["F"]["windows"]) if a["region"] == "post"]  # fmt: skip
        scored = [(n, x - y) for n, x, y, *_ in rows if x is not None and y is not None]
        share = [(n, x - y) for n, _, _, x, y in rows]
        total = lambda pairs: sum(n * v for n, v in pairs)
        gain.append(total(scored) / sum(n for n, _ in scored) if scored else np.nan)
        cover.append(total(share) / sum(n for n, _ in share))
        area.append((total(scored), total(share)))
    gain, cover = np.array(gain), np.array(cover)
    known = ~np.isnan(gain)
    return {
        "mcc": estimate(gain), "coverage": estimate(cover),
        "mcc_area": estimate([a for a, _ in area]), "coverage_area": estimate([b for _, b in area]),
        "region": stats.joint_region(gain[known], cover[known]) if known.sum() > 2 else None,
    }  # fmt: skip


def moderator(runs: list, arm: str) -> dict:
    """RQ5: net corrected decisions per 1,000 rows decided by rules that were valid but unfaithful
    in the window before, and by all others, in total and by true class."""
    out = {}
    for group, inside in (("valid but unfaithful", lambda s: s == "valid-unfaithful"),
                          ("every other state", lambda s: s != "valid-unfaithful")):  # fmt: skip
        for label, classes in (("all", ("benign", "attack")), ("benign", ("benign",)), ("attack", ("attack",))):
            values, rows = [], 0
            for r in runs:
                cells = [c for s, by in r[arm]["staleness"]["moderator"].items() if inside(s) for k, c in by.items() if k in classes]
                n = sum(c["rows"] for c in cells)
                rows += n
                values.append(1000 * sum(c["net"] for c in cells) / n if n else np.nan)
            out[f"{group}, {label}"] = estimate(values) | {"rows": rows, "empty": rows == 0}
    return out
