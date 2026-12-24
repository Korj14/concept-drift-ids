"""From results to sentences (protocol 8.7). Every wording here was fixed before any result."""
from .analysis import EQUIVALENCE, NATURAL, NEGATIVE, NO_MAINTENANCE, NO_RULES, NOT_SHOWN, OLD, POSITIVE, SECOND
from .settings import MARGIN_MCC, MARGIN_MCSC

DATASET = {**{s: "CIC-IDS2017" for s in ("SC1", "SC2", "SC3", "SC4")}, "SC5": "APPRAISE", "SC6": "CSE-CIC-IDS2018", "SC7": "CSE-CIC-IDS2018"}
SCOPE = (
    "Scope of every headline: labels that arrive late but complete, drift that is not adversarial, binary flow "
    "detection, and transparency understood as rule coverage."
)
RATES = (
    "Chance of a false claim within one scenario: at most 0.05 in each family and 0.10 over both; counting the labels "
    "superior and inferior, 0.06 for detection, 0.075 for explanation and 0.135 over both."
)
NO_INITIAL = "a detector with almost no initial rules"
ONLY_WITH = "the rule is met with SC6 and SC7 but not without them"
UNMAINTAINED = "H5 then describes rules that were not maintained after the boundary."
DIVIDES = "The attribution then shows how the harm divides among the operator groups."
PRIOR = " This agrees with most prior ablations; the evidence is mixed."
SINGLE = (
    "The tests of a single scenario are not adjusted across scenarios: over six confirmatory scenarios the chance of at "
    "least one false claim could reach 0.81."
)
GROUP = {"wd": "Withdrawal", "add": "Addition"}
ALL_FOUR = {"add": "addition", "wd": "withdrawal", "re": "reactivation", "cr": "confidence refresh"}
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


def _show(v) -> str:
    """Three decimals. A value that would be shown as 0 without being 0 keeps its sign and size."""
    text = f"{v:+.3f}"
    return "0" if v == 0 else f"{v:+.0e}" if float(text) == 0 else text


def _ends(ends) -> str:
    return f"[{_show(ends[0])}, {_show(ends[1])}]"


def _value(r) -> str:
    if r.get("ci95") is None or r["ci95"][0] == r["ci95"][1]:
        return f"{_show(r['mean'])} in every seed" if r["mean"] is not None else "no value"
    return f"{_show(r['mean'])}, 95% interval {_ends(r['ci95'])}"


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
        # The rule asks for the largest value, however small its lead. So the runner-up is always named.
        points = a.get("compared") or {g: r["mean"] for g, r in a["shapley"].items()}
        second = max((g for g in points if g != lead), key=points.get)
        text = (MOST if a["most"] else LARGEST)[lead].format(base=base) + (PRIOR if lead == "add" else "")
        # Across scenarios the four may be compared by plain means (synthesise_dominance), which are not the pooled values.
        how = " (plain means over the same scenarios, because a group is constant in one of them)" if a.get("plain_means") else ""
        return f"{text} Its Shapley value is {_show(points[lead])} MCC; the next is {ALL_FOUR[second]} with {_show(points[second])}, a difference of {_show(points[lead] - points[second])}{how}."
    return f"{GROUP[lead]} receives more Shapley credit than {GROUP['add' if lead == 'wd' else 'wd'].lower()}, but not robustly."


def four_shares(a) -> str:
    """The Shapley values of all four groups (8.1, 8.2), whatever the rule says."""
    said = [f"{name} {_value(a['shapley'][g]) if a['shapley'][g] else 'no synthesis'}" for g, name in ALL_FOUR.items()]
    pooled = ", pooled by the synthesis model" if "compared" in a else ""
    return f"Division of the gain over frozen rules among the operator groups (Shapley values, MCC{pooled}): {'; '.join(said)}."


def coverage_attribution(outcome, tail="") -> str:
    start = "In terms of class-balanced correct rule coverage, "
    return start + {
        NEGATIVE: "addition contributed more than withdrawal, partly by construction",
        POSITIVE: "withdrawal contributed more than addition",
    }.get(outcome, "no difference between withdrawal and addition was shown") + f"{tail}."


def hybrid_against_detector(outcome, value) -> str:
    text = {POSITIVE: "better than", NEGATIVE: "worse than", NOT_SHOWN: "not measurably different from"}
    return f"The maintained hybrid was {text[outcome]} the detector alone ({value})."


def timing(h, r, gains=None, where="") -> tuple:
    """RQ3: the four outcomes, for MCC (H3) or MCSC (H3m): the sentence, and what has to be added.
    `where` is the scope of a synthesis claim, which has no single small difference and no single
    bound on unseen seeds."""
    what = "" if h == "H3" else " in class-balanced correct rule coverage"
    margin = f"{MARGIN_MCC:.2f} MCC" if h == "H3" else f"{MARGIN_MCSC:.2f} in class-balanced correct rule coverage"
    if r["outcome"] == "superior":
        return f"Maintenance timed with detector updates by the supervised signal outperformed a fixed schedule{what}.", ""
    if r["outcome"] == "inferior":
        return f"A fixed schedule outperformed signal-timed maintenance{what}.", ""
    if r["outcome"] == "inconclusive":
        return f"The study could not distinguish the two within ±{margin}.", ""
    text = f"Timing rule maintenance by the supervised drift signal gave no benefit as large as {margin} over a fixed schedule"
    if h == "H3":
        text += ", in line with much of the model-retraining literature"
    if r.get("no_gain_anywhere") or gains and all(g["ci95"] is None and g["mean"] <= 0 or g["ci95"] is not None and g["ci95"][0] <= 0 for g in gains):
        text += ", in streams where maintenance itself showed no measurable " + ("effect" if h == "H3" else "gain in it")
    more = ""
    if where:
        text += f", {where}."
        if r.get("unseen_share"):
            more += f" In a pooled scenario without an outlying seed, up to {100 * r['unseen_share']:.1f}% of all seeds could behave differently without one having been seen."
        return text, more
    text += "."
    for who, g in zip(("signal-timed", "scheduled"), gains or ()):  # "no measurable effect" also covers a loss (8.7)
        if g["ci95"] is not None and g["ci95"][1] < 0:
            more += f" Against frozen rules, {who} maintenance made it worse ({_value(g)})."
    if r["small_difference"]:
        arm = "signal-timed maintenance" if r["mean"] > 0 else "the fixed schedule"
        more += f" A small difference in favour of {arm} was detected, below the margin."
    if r["seed_dependent"]["label"]:
        more += f" The two are equivalent on average, but seed-dependent ({r['seed_dependent']['outliers']} outlying seeds"
        more += "; the test on trimmed means does not reject)." if r["seed_dependent"]["trimmed_test_fails"] else ")."
    if not r["seed_dependent"]["outliers"]:
        more += f" Up to {100 * r['unseen_share']:.1f}% of all seeds could behave differently without one having been seen."
    return text, more


def both_timings(said: dict, differ: bool) -> list:
    """H3 and H3m. If they differ, both stand in one sentence (8.7), and what is added follows it."""
    if not differ or len(said) < 2:
        return [text + more for text, more in said.values()]
    (one, _), (two, _) = said["H3"], said["H3m"]
    return [f"{one.rstrip('.')}; but in the other measure: {two[0].lower()}{two[1:]}" + "".join(f" For {h}:{more}" for h, (_, more) in said.items() if more)]


def rebuild(consistent, extra: dict, before=None) -> str:
    """M-reb, only at the synthesis level (8.7). `consistent` is conditions 1-3 of 8.4 on MCC;
    `before` is the same for SC2 to SC5."""
    pooled, meets = consistent["pooled"], consistent["meets"]
    tail = "; ".join(f"{k}: {v}" for k, v in extra.items())
    note = " (an estimate, not adjusted, and outside the stated error rates)"
    advice = " Maintenance rule by rule is not recommended for its detection."
    ends = f", {streams({'': consistent['scenarios']})}, {_value(pooled)}" if pooled else ", with fewer than three evaluable scenarios"
    if meets and before is not None and before["meets"] != meets:
        ends += f"; {ONLY_WITH}"
    if meets == POSITIVE:
        text, advice = "Maintaining single rules detected better than rebuilding the rule layer", ""
    elif meets == NEGATIVE:
        text = "Rebuilding the whole rule layer detected better than maintaining single rules"
    else:
        text = "The study did not distinguish the two"
    return f"Rule-by-rule maintenance against rebuilding the whole layer, MCC. {text}{ends}{note}{'; ' if tail else ''}{tail}.{advice}"


def rebuild_extra(r) -> dict:
    """What the sentence on M-reb must also give: differences in MCSC, coverage and churn, and the
    share of rows on which the rebuilt layer was empty."""
    value = lambda m: f"{_show(r[m]['pooled']['mean'])} {_ends(r[m]['pooled']['ci95'])}" if r[m]["pooled"] else "no synthesis"
    out = {f"difference in {w}": value(m) for m, w in (("mcsc", "class-balanced correct rule coverage"), ("coverage", "coverage"), ("churn", "churn"))}
    if r["empty"]["mean"] is not None:
        out["share of post-region rows on which the rebuilt layer was empty"] = f"{100 * r['empty']['mean']:.1f}%"
    return out


def left_out(h, left: dict) -> list:
    """Scenarios that did not enter a synthesis, each with its reason and value (8.2)."""
    value = lambda why: "no value" if why["value"] is None else f"its value is {why['value']:+.3f}"
    return [f"{h}: {s} is left out ({why['why'] or why['reason']}; {value(why)})." for s, why in left.items() if isinstance(why, dict)]


def corrected(results: dict) -> list:
    """The corrected data beside the original, on the same seeds (end of 11.5). Estimates only."""
    out = []
    for h, r in results.items():
        text = f"Corrected data, {h}: {_value(r['corrected'])}; the same {r['original']['n']} seeds on the original data: {_value(r['original'])}."
        out.append(text + (" The sign differs." if r["sign_differs"] else ""))
    return out


def early_check(verdict, values: dict) -> list:
    """The early check beside the main results, whatever it said (10.1)."""
    out = [f"The early check gave the verdict: {verdict}."]
    for name, r in values.items():
        text = f"{name}: extra loss after the change {_value(r['H1'])}, over {r['H1']['n']} seeds"
        share = r["F, coverage pre"]["mean"]  # below 1% the rules were never put to the test (8.2)
        out.append(text + (f"; before it, the frozen rules decided {100 * share:.1f}% of the rows." if share is not None else "."))
    return out


def beside(e) -> list:
    """What stands beside the sentences of one scenario: coverage, rebuild, forest, power."""
    share = e["arms"]["M-drift"]["numbers"]["regions/post/coverage"]
    out = [f"With signal-timed maintenance, rules decided {100 * share['mean']:.1f}% of the rows after the change."]
    out.append(
        f"Cost of rule authority after the change, the detector alone minus frozen rules, MCC: {_value(e['secondary']['N - F']['mcc'])}. "
        "Only the difference between after and before (H1) is the cost of staleness."
    )
    for m, what in (("mcc", "MCC"), ("mcsc", "class-balanced correct rule coverage")):
        gains = [f"{who} {_value(e['tests']['gains'][a][m])}" for a, who in (("M-drift", "timed by the signal"), ("M-per", "on a schedule"))]
        out.append(f"Gain of maintenance over frozen rules, {what}: {'; '.join(gains)}.")
    out.append(four_shares(e["tests"]["attribution"]))
    out.append(f"Withdrawal as the only group minus addition as the only group, MCC: {_value(e['tests']['attribution']['wd_minus_add_alone'])}.")
    r = e["secondary"]["M-drift - M-reb"]["mcc"]
    if NO_MAINTENANCE in e["tests"]["blocked"].values():
        out.append(f"Single rules maintained against the whole layer rebuilt: not evaluable, {NO_MAINTENANCE}.")
    else:
        out.append(f"Single rules maintained against the whole layer rebuilt, MCC: {_value(r)} (an estimate, not adjusted).")
    if "forest" in e:
        out += [forest(a, e["forest"][f"{a} - ARF, post"]) for a in ("N", "M-drift")]
        out.append("Late labels are a known handicap for a forest with drift detectors.")
    out += corrected(e.get("corrected", {}))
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
            out.append(hybrid_against_detector(h["H5"]["outcome"], _value(h["H5"])))
        if a["pattern"] == "E":
            out.append(DIVIDES)
    no_rules = NO_RULES in a["blocked"].values()
    base = NO_INITIAL if no_rules else "frozen rules"
    if not a["pattern"]:
        out.append("No core pattern is assigned: " + "; ".join(sorted({f"{x}" for x in a["blocked"].values()})) + ".")
        for k in ("H1", "HR", "H5"):
            if h[k]["outcome"]:
                over = f", over {base}" if k == "HR" else ""
                out.append(f"{k}: {h[k]['outcome']}{over} ({_value(h[k])}).")
    for k, r in h.items():
        if r["reason"]:
            out.append(f"{k} is not evaluable: {r['reason']}. The estimate is {_value(r)}, without a test.")
        elif r["status"] == "degenerate":
            out.append(f"{k} is degenerate: every seed gives {r['constant']:+.3f}.")
    if h["H2"]["outcome"]:
        tail = f", over {base}" if no_rules else ""
        out.append(attribution(a["attribution"], base) + (f" (The comparison is{tail.replace(',', '')}.)" if no_rules and not a["attribution"]["dominance"] else ""))
        out.append(coverage_attribution(h["H2m"]["outcome"], tail))
    said = {k: timing(k, h[k], [a["gains"][x][m] for x in ("M-drift", "M-per")]) for k, m in (("H3", "mcc"), ("H3m", "mcsc")) if h[k]["outcome"]}
    out += both_timings(said, h["H3"]["outcome"] != h["H3m"]["outcome"])
    if NO_MAINTENANCE in a["blocked"].values() and h["H5"]["outcome"]:
        out.append(UNMAINTAINED)
    return out + [RATES, SINGLE, SCOPE]


# ------------------------------------------------------------------ the synthesis
def streams(pools: dict) -> str:
    """The least that a claim of the synthesis has to say about its data (8.7). `pools`: {claim: the
    scenarios it was tested on}. Claims that rest on different streams are listed apart."""
    alike = {}
    for claim, names in pools.items():
        alike.setdefault(tuple(names), []).append(claim)

    def listed(names):
        by_data = {}
        for s in names:
            by_data.setdefault(DATASET[s], []).append(s)
        return "; ".join(f"{d}: {', '.join(v)}" for d, v in by_data.items())

    parts = [listed(n) if len(alike) == 1 else f"for {' and '.join(c)}, {listed(n)}" for n, c in alike.items()]
    return "on average across the pooled streams (" + " | ".join(parts) + ")"


def scope(claims, primary, before) -> str:
    """The narrowest scope that every claim of a sentence supports. `claims`: hypotheses."""
    find = lambda syn, h: (syn["equivalence"] if h in EQUIVALENCE else syn["directions"] if h in syn["directions"] else {"dominance": syn["dominance"]})[h]
    text = streams({h: find(primary, h)["scenarios"] for h in claims if h != "dominance"})  # dominance rests on H2
    wide = all(find(primary, h)["wider"].get("second dataset") for h in claims)
    natural = all(find(primary, h)["wider"].get("natural") for h in claims)
    first, now = before["dominance"], primary["dominance"]
    agrees = lambda h: (  # SC2 to SC5 meet the same rule; "most" only counts where the sentence says it
        first["dominance"] and first["leader"] == now["leader"] and (first["most"] or not now["most"])
        if h == "dominance" else find(before, h)["meets"] == find(primary, h)["meets"]
    )  # fmt: skip
    alike = all(agrees(h) for h in claims)
    if wide:  # the first dataset is named only if SC2 to SC5 meet the rule as well (8.7)
        text += "; also on constructed streams from " + (f"{OLD} and " if alike else "") + DATASET[SECOND[0]]
    if natural:
        text += f"; also in natural traffic from {DATASET[NATURAL]}"
    if not alike:
        text += f"; {ONLY_WITH}"
    return text


def pooled_values(syn, title) -> str:
    """Every estimand of a synthesis with its interval, whether or not it meets its rule (8.2)."""
    parts = []
    for h, r in (syn["directions"] | syn["equivalence"]).items():
        said = {True: "meets its rule", False: "misses its rule", None: "misses its rule"}.get(r["meets"], f"meets its rule ({r['meets']})")
        parts.append(f"{h} {said}, {_value(r['pooled'])}" if r["pooled"] else f"{h}: no synthesis")
    return f"{title}: pattern {syn['pattern'] or 'none'}; " + "; ".join(parts) + "."


def headline(primary, before, scenarios) -> list:
    letters = [f"{s}{' (exploratory)' if s == 'SC1' else ''} {a['pattern'] or 'none'}" for s, a in scenarios.items()]
    out = ["Core patterns by scenario: " + ", ".join(letters) + "."]
    d = primary["directions"]
    meets = {h: d[h]["meets"] for h in d}
    pooled = lambda h: _value(d[h]["pooled"]) if d[h]["pooled"] else "no synthesis: fewer than three evaluable scenarios"
    if primary["pattern"] is None:
        failed = [h for h in ("H1", "HR") if meets[h] is None]
        missed = lambda h: f"{h} misses its rule ({pooled(h)})" if d[h]["pooled"] else f"{h} has {pooled(h)}"
        out.append(
            "Heterogeneous or inconclusive: " + "; ".join(missed(h) for h in failed)
            + ". There is no general headline. The results of each scenario are the result. This is not evidence of no effect."
        )  # fmt: skip
        for h in ("H1", "HR"):  # what does meet its rule is said as well, also when it is unfavourable (9)
            if meets[h]:
                out.append(f"{h} by itself: {meets[h]} ({pooled(h)}), {scope([h], primary, before)}.")
        if meets["H5"]:
            out.append(f"{hybrid_against_detector(meets['H5'], pooled('H5'))} This holds {scope(['H5'], primary, before)}.")
    else:
        claims = ["H1", "HR"] + (["H5"] if meets["H5"] and primary["pattern"] in "AB" else [])
        text = core(primary["pattern"], meets["H1"], meets["HR"], meets["H5"], pooled("H5"), whole=True)
        out.append(f"Pattern {primary['pattern']}, {scope(claims, primary, before)}. {text}")
        if primary["pattern"] in "CE":
            if meets["H5"]:
                out.append(f"{hybrid_against_detector(meets['H5'], pooled('H5'))} This holds {scope(['H5'], primary, before)}.")
            else:
                out.append(f"Whether the hybrid beats the detector alone is heterogeneous or inconclusive ({pooled('H5')}).")
        if primary["pattern"] == "E":
            out.append(DIVIDES)
    idle = [s for s in d["H5"]["scenarios"] if NO_MAINTENANCE in scenarios[s]["blocked"].values()]
    if idle:
        out.append(f"In {', '.join(idle)}, no maintenance was carried out after the change. Its H5 is in the pooled value, but describes rules that were not maintained after the boundary.")
    without = [s for s in d["HR"]["scenarios"] if NO_RULES in scenarios[s]["blocked"].values()]
    if without:
        out.append(f"In {', '.join(without)}, the comparison with frozen rules is one with {NO_INITIAL}.")
    if meets["H2"]:
        dom = primary["dominance"]
        claims = ["HR", "H2", "dominance"] if dom["dominance"] else ["H2"]
        out.append(f"{attribution(dom)} This holds {scope(claims, primary, before)}.")
        out.append(four_shares(dom))
    else:
        out.append("The attribution to operator groups is reported as estimated.")
    if meets["H2m"]:
        out.append(f"{coverage_attribution(meets['H2m'])} This holds {scope(['H2m'], primary, before)}.")
    else:
        out.append(f"In terms of class-balanced correct rule coverage, withdrawal against addition is heterogeneous or inconclusive ({pooled('H2m')}).")
    said = {}
    for h in EQUIVALENCE:
        e, more = primary["equivalence"][h], ""
        margin = f"±{EQUIVALENCE[h][0]:.2f} {'MCC' if h == 'H3' else 'in class-balanced correct rule coverage'}"
        if e["meets"]:
            text, more = timing(h, {"outcome": "equivalent"} | {k: e[k] for k in ("no_gain_anywhere", "unseen_share")}, where=scope([h], primary, before))
            for key, words in (("not_equivalent_alone", "Not equivalent on their own"), ("trivial", "Trivial, because maintenance showed no measurable gain there"),
                               ("seed_dependent", "Equivalent on average, but seed-dependent")):  # fmt: skip
                if e[key]:
                    more += f" {words}: {', '.join(e[key])}."
        elif e["pooled"]:
            text = f"Whether signal-timed and scheduled maintenance are equivalent within {margin} is heterogeneous or inconclusive ({_value(e['pooled'])})."
        else:
            text = f"Whether signal-timed and scheduled maintenance are equivalent within {margin} has no synthesis: fewer than three evaluable scenarios."
        said[h] = (text, more)
    out += both_timings(said, primary["equivalence"]["H3"]["meets"] != primary["equivalence"]["H3m"]["meets"])
    for h in d:
        for s in d[h]["wider"].get("same sign only", []):
            out.append(f"{h}: {s} pointed the same way but did not establish it.")
    for h, r in (d | primary["equivalence"]).items():
        out += left_out(h, r["left_out"])
    out.append(pooled_values(primary, "All pooled scenarios"))
    out.append(pooled_values(before, "SC2 to SC5 alone"))
    out.append("The intervals of the synthesis are not adjusted across estimands.")
    if any("; also " in x for x in out):
        out.append("Wider wording rests on the tests of single scenarios. " + SINGLE)
    return out + [SCOPE]
