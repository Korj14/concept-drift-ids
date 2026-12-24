"""From results to sentences (protocol 8.7). Every wording here was fixed before any result."""
from .analysis import EQUIVALENCE, NATURAL, NEGATIVE, NO_RULES, NOT_SHOWN, OLD, POSITIVE, SECOND
from .settings import MARGIN_MCC, MARGIN_MCSC

DATASET = {**{s: "CIC-IDS2017" for s in ("SC1", "SC2", "SC3", "SC4")}, "SC5": "APPRAISE", "SC6": "CSE-CIC-IDS2018", "SC7": "CSE-CIC-IDS2018"}
SCOPE = (
    "Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow "
    "detection, and transparency understood as rule coverage."
)
SINGLE = (
    "The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at "
    "least one false claim could reach 0.81."
)
GROUP = {"wd": "Withdrawal", "add": "Addition"}
MOST = {
    "wd": "Most of the improvement over {base} comes from withdrawing rules that failed validation, which hands their "
    "rows back to the adaptive detector, and more than from learning new rules.",
    "add": "Most of the improvement over {base} comes from adding and refining rules, and more than from withdrawing "
    "rules that failed validation.",
}
LARGEST = {
    "wd": "Withdrawing rules that failed validation contributed the largest share of the improvement over {base}.",
    "add": "Adding and refining rules contributed the largest share of the improvement over {base}.",
}


def _ends(ends, digits=3) -> str:
    return f"[{ends[0]:+.{digits}f}, {ends[1]:+.{digits}f}]"


def _value(r) -> str:
    if r.get("ci95") is None or r.get("status") == "degenerate":
        return f"{r['mean']:+.3f} in every seed" if r["mean"] is not None else "no value"
    return f"{r['mean']:+.3f}, 95% interval {_ends(r['ci95'])}"


# ------------------------------------------------------------------ core pattern
def core(pattern, h1, hr, h5, h5_value, whole=False) -> str:
    """The headline. `whole` is the wording at the synthesis level."""
    if pattern == "A":
        text = (
            "A rule layer sharing authority with an adaptive detector goes stale at a measurable cost. Maintaining the "
            "rules improves detection over frozen rules after the shift, and keeps a rule-based account for a stated "
            "share of decisions."
        )
        if h5 == POSITIVE:
            return text + " The maintained hybrid also detects better than the detector alone."
        if whole:
            return text + f" Whether the hybrid beats the detector alone is heterogeneous or inconclusive ({h5_value})."
        if h5 is None:
            return text
        return text + f" No detection loss against the detector alone was shown ({h5_value})."
    if pattern == "B":
        return (
            "Stale rule authority costs detection. Maintenance reduces the cost of rule authority but does not remove "
            "it, and RQ4 quantifies the trade it buys."
        )
    if pattern == "C":
        text = "Under these drifts, rule-layer staleness did not measurably cost detection beyond the cost of fusion itself"
        text += ": rule authority cost less after the shift than before it." if h1 == NEGATIVE else "."
        return text + {
            POSITIVE: " Maintenance nevertheless improved on frozen rules.",
            NOT_SHOWN: " Maintenance made no measurable difference.",
            NEGATIVE: " Maintenance made detection worse.",
        }[hr]
    if pattern == "D":
        return "Stale rule authority costs detection, and this maintenance did not measurably improve on frozen rules."
    return "Stale rule authority costs detection, and maintaining the rules made detection worse."


# ------------------------------------------------------------------ overlays
def attribution(a, base="frozen rules") -> str:
    lead = a["leader"]
    if lead is None:
        return "The attribution to operator groups is reported as estimated."
    if a["dominance"]:
        return (MOST if a["most"] else LARGEST)[lead].format(base=base)
    return f"{GROUP[lead]} receives more Shapley credit than {GROUP['add' if lead == 'wd' else 'wd'].lower()}, but not robustly."


def coverage_attribution(outcome) -> str:
    start = "In terms of class-balanced correct rule coverage, "
    return start + {
        NEGATIVE: "addition contributed more than withdrawal, partly by construction.",
        POSITIVE: "withdrawal contributed more than addition.",
    }.get(outcome, "no difference between withdrawal and addition was shown.")


def timing(h, r, gains=None) -> str:
    """RQ3 for one scenario: the four outcomes, for MCC (H3) or MCSC (H3m)."""
    what = "" if h == "H3" else " in class-balanced correct rule coverage"
    margin = f"{MARGIN_MCC:.2f} MCC" if h == "H3" else f"{MARGIN_MCSC:.2f} in class-balanced correct rule coverage"
    if r["outcome"] == "superior":
        return f"Maintenance timed with detector updates by the supervised signal outperformed a fixed schedule{what}."
    if r["outcome"] == "inferior":
        return f"A fixed schedule outperformed signal-timed maintenance{what}."
    if r["outcome"] == "inconclusive":
        return f"The study could not distinguish the two within ±{margin}."
    text = f"Timing rule maintenance by the supervised drift signal gave no benefit as large as {margin} over a fixed schedule"
    if h == "H3":
        text += ", in line with much of the model-retraining literature"
    if gains and all(g["ci95"] is None and g["mean"] <= 0 or g["ci95"] is not None and g["ci95"][0] <= 0 for g in gains):
        text += ", in streams where maintenance itself showed no measurable effect"
    text += "."
    if r["small_difference"]:
        arm = "signal-timed maintenance" if r["mean"] > 0 else "the fixed schedule"
        text += f" A small difference in favour of {arm} was detected, below the margin."
    if r["seed_dependent"]["label"]:
        text += f" The two are equivalent on average, but seed-dependent ({r['seed_dependent']['outliers']} outlying seeds)."
    else:
        text += f" Up to {100 * r['unseen_share']:.1f}% of all seeds could behave differently without one having been seen."
    return text


def rebuild(consistent, extra: dict) -> str:
    """M-reb, only at the synthesis level (8.7). `consistent` is conditions 1-3 of 8.4 on MCC."""
    pooled, meets = consistent["pooled"], consistent["meets"]
    tail = "; ".join(f"{k}: {v}" for k, v in extra.items())
    note = " (an estimate, not adjusted, and outside the stated error rates)"
    advice = " Maintenance rule by rule is not recommended for its detection."
    ends = f", 95% interval {_ends(pooled['ci95'])}" if pooled else ", with fewer than three evaluable scenarios"
    if meets == POSITIVE:
        text, advice = "Maintaining single rules detected better than rebuilding the rule layer", ""
    elif meets == NEGATIVE:
        text = "Rebuilding the whole rule layer detected better than maintaining single rules"
    else:
        text = "The study did not distinguish the two"
    return f"{text}{ends}{note}; {tail}.{advice}" if tail else f"{text}{ends}{note}.{advice}"


def rebuild_extra(r) -> dict:
    """What the sentence on M-reb must also give: differences in MCSC, coverage and churn, and the
    share of rows on which the rebuilt layer was empty."""
    value = lambda m: f"{r[m]['pooled']['mean']:+.3f} {_ends(r[m]['pooled']['ci95'])}" if r[m]["pooled"] else "no synthesis"
    out = {f"difference in {w}": value(m) for m, w in (("mcsc", "class-balanced correct rule coverage"), ("coverage", "coverage"), ("churn", "churn"))}
    if r["empty"]["mean"] is not None:
        out["share of post-region rows on which the rebuilt layer was empty"] = f"{100 * r['empty']['mean']:.1f}%"
    return out


def beside(e) -> list:
    """What stands beside the sentences of one scenario: coverage, rebuild, forest, power."""
    share = e["arms"]["M-drift"]["numbers"]["regions/post/coverage"]
    out = [f"With signal-timed maintenance, rules decided {100 * share['mean']:.1f}% of the rows after the change."]
    r = e["secondary"]["M-drift - M-reb"]["mcc"]
    out.append(f"Single rules maintained against the whole layer rebuilt, MCC: {_value(r)} (an estimate, not adjusted).")
    if "forest" in e:
        out += [forest(a, e["forest"][f"{a} - ARF, post"]) for a in ("N", "M-drift")]
        out.append("Late labels are a known handicap for a forest with drift detectors.")
    if e["underpowered"]:
        out.append("H3 was declared underpowered before the results were opened.")
    if e["failed_seeds"]:
        out.append(f"{len(e['failed_seeds'])} seeds had a failure; they are listed in the results.")
    return out


def forest(arm, r) -> str:
    who = {"N": "The detector alone", "M-drift": "The maintained hybrid"}[arm]
    if r["ci95"] and r["ci95"][0] > 0:
        return f"{who} detected better than an adaptive random forest with default settings ({_value(r)})."
    if r["ci95"] and r["ci95"][1] < 0:
        return f"{who} detected worse than an adaptive random forest with default settings ({_value(r)})."
    return f"{who} against an adaptive random forest with default settings: no difference was established ({_value(r)})."


# ------------------------------------------------------------------ one scenario
def scenario(name: str, a: dict) -> list:
    where = f"{name}, {'natural traffic' if name == NATURAL else 'a constructed stream'} from {DATASET[name]}"
    out = [f"Data: {where}; {a['n']} seeds."]
    if name == "SC1":
        out.append("This scenario is exploratory. It cannot set a headline.")
    h = a["hypotheses"]
    if a["void"]:
        return out + ["More than 10% of the seeds failed. The tests are void, and the scenario is described only."]
    if a["pattern"]:
        out.append(
            f"Pattern {a['pattern']}. "
            + core(a["pattern"], h["H1"]["outcome"], h["HR"]["outcome"], h["H5"]["outcome"], _value(h["H5"]))
        )
        if a["pattern"] in "CDE" and h["H5"]["outcome"]:
            text = {POSITIVE: "better than", NEGATIVE: "worse than", NOT_SHOWN: "not measurably different from"}
            out.append(f"The maintained hybrid was {text[h['H5']['outcome']]} the detector alone ({_value(h['H5'])}).")
        if a["pattern"] == "E":
            out.append("The attribution then shows how the harm divides among the operator groups.")
    else:
        out.append("No core pattern is assigned: " + "; ".join(sorted({f"{x}" for x in a["blocked"].values()})) + ".")
        for k in ("H1", "HR", "H5"):
            if h[k]["outcome"]:
                out.append(f"{k}: {h[k]['outcome']} ({_value(h[k])}).")
    for k, r in h.items():
        if r["reason"]:
            out.append(f"{k} is not evaluable: {r['reason']}. The estimate is {_value(r)}, without a test.")
        elif r["status"] == "degenerate":
            out.append(f"{k} is degenerate: every seed gives {r['constant']:+.3f}.")
    base = "a detector with almost no initial rules" if NO_RULES in a["blocked"].values() else "frozen rules"
    if h["H2"]["outcome"]:
        out.append(attribution(a["attribution"], base))
        out.append(coverage_attribution(h["H2m"]["outcome"]))
    said = [timing(k, h[k], [a["gains"][x]["mcc"] for x in ("M-drift", "M-per")] if k == "H3" else None) for k in ("H3", "H3m") if h[k]["outcome"]]
    if len(said) == 2 and h["H3"]["outcome"] != h["H3m"]["outcome"]:
        said = [f"{said[0].rstrip('.')}; but in the other measure: {said[1][0].lower()}{said[1][1:]}"]  # one sentence (8.7)
    out += said
    return out + [SINGLE, SCOPE]


# ------------------------------------------------------------------ the synthesis
def scope(claims, primary, before) -> str:
    """The narrowest scope that every claim of a sentence supports. `claims`: hypotheses."""
    names = primary["scenarios"]
    by_data = {}
    for s in names:
        by_data.setdefault(DATASET[s], []).append(s)
    text = "on average across the pooled streams (" + "; ".join(f"{d}: {', '.join(v)}" for d, v in by_data.items()) + ")"
    find = lambda syn, h: (syn["equivalence"] if h in EQUIVALENCE else syn["directions"] if h in syn["directions"] else {"dominance": syn["dominance"]})[h]
    wide = all(find(primary, h)["wider"].get("second dataset") for h in claims)
    natural = all(find(primary, h)["wider"].get("natural") for h in claims)
    agrees = lambda h: (
        before["dominance"]["dominance"] and before["dominance"]["leader"] == primary["dominance"]["leader"]
        if h == "dominance" else find(before, h)["meets"] == find(primary, h)["meets"]
    )  # fmt: skip
    if wide:
        text += f"; also on constructed streams from {OLD} and {DATASET[SECOND[0]]}"
    if natural:
        text += f"; also in natural traffic from {DATASET[NATURAL]}"
    if not all(agrees(h) for h in claims):
        text += "; the rule is met with SC6 and SC7 but not without them"
    return text


def headline(primary, before, scenarios) -> list:
    out = [f"Core patterns by scenario: " + ", ".join(f"{s} {a['pattern'] or 'none'}" for s, a in scenarios.items()) + "."]
    d = primary["directions"]
    meets = {h: d[h]["meets"] for h in d}
    pooled = lambda h: _value(d[h]["pooled"]) if d[h]["pooled"] else "no synthesis: fewer than three evaluable scenarios"
    if primary["pattern"] is None:
        failed = [h for h in ("H1", "HR") if meets[h] is None]
        out.append(
            "Heterogeneous or inconclusive: " + "; ".join(f"{h} misses its rule ({pooled(h)})" for h in failed)
            + ". There is no general headline. The results of each scenario are the result. This is not evidence of no effect."
        )  # fmt: skip
    else:
        claims = ["H1", "HR"] + (["H5"] if meets["H5"] and primary["pattern"] in "AB" else [])
        text = core(primary["pattern"], meets["H1"], meets["HR"], meets["H5"], pooled("H5"), whole=True)
        out.append(f"Pattern {primary['pattern']}, {scope(claims, primary, before)}. {text}")
    if meets["H2"]:
        dom = primary["dominance"]
        claims = ["HR", "H2", "dominance"] if dom["dominance"] else ["H2"]
        out.append(f"{attribution(dom)} This holds {scope(claims, primary, before)}.")
    else:
        out.append("The attribution to operator groups is reported as estimated.")
    out.append(coverage_attribution(meets["H2m"]))
    for h in EQUIVALENCE:
        e = primary["equivalence"][h]
        margin = f"±{EQUIVALENCE[h][0]:.2f} {'MCC' if h == 'H3' else 'in class-balanced correct rule coverage'}"
        if e["meets"]:
            text = f"Signal-timed and scheduled maintenance were equivalent within {margin}, {scope([h], primary, before)}."
            for key, words in (("not_equivalent_alone", "Not equivalent on their own"), ("trivial", "Trivial, because maintenance showed no measurable gain there"),
                               ("seed_dependent", "Equivalent on average, but seed-dependent")):  # fmt: skip
                if e[key]:
                    text += f" {words}: {', '.join(e[key])}."
        else:
            text = f"Whether signal-timed and scheduled maintenance are equivalent within {margin} is heterogeneous or inconclusive."
        out.append(text)
    for h in d:
        for s in d[h]["wider"].get("same sign only", []):
            out.append(f"{h}: {s} pointed the same way but did not establish it.")
        for s, why in d[h]["left_out"].items():
            if isinstance(why, dict):
                out.append(f"{h}: {s} is left out ({why['reason']}; its value is {why['value']:+.3f}).")
    out.append("The intervals of the synthesis are not adjusted across estimands.")
    return out + [SCOPE]
