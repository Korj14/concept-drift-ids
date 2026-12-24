"""The analysis plan (protocol 8): scenario tests, synthesis, secondary estimates.

Input is one table per scenario: table[arm][name] is an array with one value per seed, all arrays in
the same order of seeds. Names are "<metric> <region>", for example "mcc post"; M-drift also has
"maintained" (completed transactions that were opened in the post region) and all maintained arms
have "completed". `outcomes_to_table` makes such a table from the records of the runs.
"""
import numpy as np

from . import stats
from .outcomes import DETECTION, EXPLANATION
from .settings import ALPHA, COALITIONS, CONFIRMATORY_ARMS, GROUPS, MARGIN_MCC, MARGIN_MCSC, coalition_name

FAMILY_A = ("H1", "HR", "H2", "H3", "H5")
FAMILY_B = ("H2m", "H3m")
EQUIVALENCE = {"H3": (MARGIN_MCC, 0.99), "H3m": (MARGIN_MCSC, 0.975)}  # margin, family interval (8.2)
DIRECTIONAL = ("H1", "HR", "H2", "H5", "H2m")
POSITIVE, NEGATIVE, NOT_SHOWN = "positive", "negative", "not shown"
NOT_EVALUABLE, DEGENERATE, VOID, TESTED = "not evaluable", "degenerate", "void", "tested"
NO_RULES = "no effective initial rule layer"
NO_MAINTENANCE = "the drift signal did not lead to maintenance"
MAX_EXCLUDED = 0.10  # 8.6

POOLED = ("SC2", "SC3", "SC4", "SC5", "SC6", "SC7")  # 8.4
POOLED_BEFORE = ("SC2", "SC3", "SC4", "SC5")
OLD, SECOND, NATURAL = "CIC-IDS2017", ("SC6", "SC7"), "SC5"


# ------------------------------------------------------------------ from runs to a table
def outcomes_to_table(runs: list) -> dict:
    """`runs`: one dict per seed, {arm: outcome of outcomes.evaluate}. An arm that failed in a run is
    absent there. Missing values become NaN; `estimate` leaves them out and counts them."""
    scores = {f"{m} {g}": (lambda o, m=m, g=g: o["regions"][g][m]) for g in ("pre", "post") for m in DETECTION + EXPLANATION}
    others = {
        "completed": lambda o: o["lifecycle"]["completed"],
        "maintained": lambda o: o["lifecycle"]["opened_in_post_and_completed"],
        "churn": lambda o: o["churn"]["mean"],
        "compatibility": lambda o: o["compatibility"]["mean"],
        "empty post": lambda o: o["empty_layer"]["post"],
    }
    value = lambda run, arm, f: np.nan if arm not in run or (v := f(run[arm])) is None else v
    arms = list(dict.fromkeys(a for r in runs for a in r))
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
        out["wider"] = {"second dataset": all(own(s) and not idle(s) for s in SECOND), "natural": own(NATURAL) and not idle(NATURAL)}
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
    out["conditions"] = [
        inside(pooled["ci90"], margin),
        all(abs(r["mean"]) < margin and inside(ninety[s], 2 * margin) for s, r in used.items()),
        not any(r["outcome"] in ("superior", "inferior") for r in used.values()),
    ]
    out["meets"] = all(out["conditions"])
    metric = "mcc" if h == "H3" else "mcsc"
    gained = lambda s: any(scenarios[s]["gains"][a][metric]["ci95"][0] > 0 for a in ("M-drift", "M-per"))
    same = lambda s: s in used and used[s]["outcome"] == "equivalent"
    out["not_equivalent_alone"] = [s for s in used if not same(s)]
    out["trivial"] = [s for s in used if same(s) and not gained(s)]
    out["seed_dependent"] = [s for s in used if same(s) and used[s]["seed_dependent"]["label"]]
    out["no_gain_anywhere"] = not any(gained(s) for s in used)
    out["unseen_share"] = max((used[s]["unseen_share"] for s in used if same(s) and not used[s]["seed_dependent"]["outliers"]), default=None)
    if out["meets"]:
        out["wider"] = {
            "second dataset": all(same(s) and gained(s) for s in SECOND), "natural": same(NATURAL) and gained(NATURAL),
        }  # fmt: skip
    return out


def synthesise_dominance(scenarios, directions, names=POOLED) -> dict:
    """The dominance rule at the synthesis level (8.1)."""
    credit = directions["H2"]["meets"]
    out = {"leader": None, "dominance": False, "most": False}
    if not credit:
        return out
    lead, sign = ("wd", 1) if credit == POSITIVE else ("add", -1)
    pick = lambda f: _pool(scenarios, names, "H2", f)[0]
    alone = pick(lambda s: s["attribution"]["wd_minus_add_alone"])
    phi = {g: pick(lambda s, g=g: s["attribution"]["shapley"][g]) for g in GROUPS}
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
        "shapley": {g: _combine(phi[g]) for g in GROUPS}, "compared": points, "plain_means": not even, "wd_minus_add_alone": _combine(alone), "above_half": half,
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


def synthesise_rebuild(each: dict, names=POOLED) -> dict:
    """M-drift against M-reb across scenarios (8.3, 8.7). `each`: results of programme.one_scenario."""
    out = {}
    for m in ("mcc", "mcsc", "coverage", "churn", "compatibility"):
        used, left = {}, {}
        for s in names:
            if s not in each:
                left[s] = "not run"
                continue
            r = each[s]["secondary"]["M-drift - M-reb"][m]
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
    if "M-reb" in table:
        out["M-drift - M-reb"] |= {m: estimate(table["M-drift"][m] - table["M-reb"][m]) for m in ("churn", "compatibility")}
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
        same = table["M-drift"]["completed"] == table["M-per"]["completed"]
        d = estimands(table)
        out["H3 and H3m where both completed equally many"] = {h: estimate(d[h][same]) for h in ("H3", "H3m")}
    return out


def _on(table, metric):
    """The estimands with another detection metric in place of MCC."""
    swap = {arm: dict(c, **{f"mcc {g}": c[f"{metric} {g}"] for g in ("pre", "post")}) for arm, c in table.items()}
    return estimands(swap)


def against_forest(table, forest) -> dict:
    """N, F and M-drift against the forest (4.1). Both hold the same seeds in the same order."""
    return {
        f"{a} - ARF, {g}": estimate(table[a][f"mcc {g}"] - forest[f"mcc {g}"]) for a in ("N", "F", "M-drift") for g in ("pre", "post")
    }  # fmt: skip


def factor(level: dict, base: dict) -> dict:
    """One factor level against its reference level (6). Both hold the same seeds in the same order."""
    contrasts = {"M-drift - F": ("M-drift", "F"), "M-drift - M-per": ("M-drift", "M-per"), "M-per - F": ("M-per", "F"),
                 "M-drift - N": ("M-drift", "N"), "N - F": ("N", "F")}  # fmt: skip
    out = {}
    for m in ("mcc", "mcsc", "coverage", "ap"):
        key = f"{m} post"
        out[m] = {f"{a}, level": estimate(level[a][key]) for a in level}
        out[m] |= {f"{a}, level minus reference": estimate(level[a][key] - base[a][key]) for a in level if a in base}
        for name, (a, b) in contrasts.items():
            if a in level and b in level:
                here = level[a][key] - level[b][key]
                out[m][f"{name}, level"] = estimate(here)
                out[m][f"{name}, level minus reference"] = estimate(here - (base[a][key] - base[b][key]))
    if "N" in level and "F" in level:
        h1 = lambda t: (t["N"]["mcc post"] - t["F"]["mcc post"]) - (t["N"]["mcc pre"] - t["F"]["mcc pre"])
        out["H1"] = {"level": estimate(h1(level)), "level minus reference": estimate(h1(level) - h1(base))}
    return out


def corrected(level: dict, base: dict) -> dict:
    """The same seeds on the corrected and on the original data (end of 11.5): RQ1, HR, RQ3 and RQ5."""
    m = lambda t, arm, region="post": t[arm][f"mcc {region}"]
    parts = {
        "H1": lambda t: (m(t, "N") - m(t, "F")) - (m(t, "N", "pre") - m(t, "F", "pre")),
        "HR": lambda t: m(t, "M-drift") - m(t, "F"),
        "H3": lambda t: m(t, "M-drift") - m(t, "M-per"),
        "H5": lambda t: m(t, "M-drift") - m(t, "N"),
    }
    out = {}
    for h, f in parts.items():
        on_corrected, on_original = f(level), f(base)
        both = ~(np.isnan(on_corrected) | np.isnan(on_original))  # a seed that lacks one of the two leaves both
        a, b = (estimate(np.where(both, d, np.nan)) for d in (on_corrected, on_original))
        out[h] = {"corrected": a, "original": b, "sign_differs": None not in (a["mean"], b["mean"]) and a["mean"] * b["mean"] < 0}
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
