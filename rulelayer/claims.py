"""From results to sentences (protocol 8.7). Every wording here was fixed before any result."""
from .analysis import EQUIVALENCE, NATURAL, NEGATIVE, NO_MAINTENANCE, NO_RULES, NOT_EVALUABLE, NOT_SHOWN, OLD, POSITIVE, SECOND, TESTED, TOO_FEW, confirmed, leads, other_question, reversed_by_further
from .settings import FURTHER_SEEDS, MARGIN_MCC, MARGIN_MCSC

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
REACTIVATION = (
    " Reactivation can act only on rules that another group has withdrawn, and a rule that is learned again counts as an addition: "
    "its share is partly a matter of construction, and Shapley credit passes part of its effect to the groups it depends on."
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


UNMET = {  # the conditions of a dominance claim (8.1)
    "recovery": "HR is positive", "credit": "H2 has a direction", "single_group": "the contrast of the single groups agrees",
    "largest": "the group has the largest share", "scenarios": "enough scenarios agree",
}  # fmt: skip


def _show(v) -> str:
    """Three decimals. A value that would be shown as 0 without being 0 keeps its sign and size."""
    text = f"{v:+.3f}"
    return "0" if v == 0 else f"{v:+.0e}" if float(text) == 0 else text


def _ends(ends) -> str:
    return f"[{_show(ends[0])}, {_show(ends[1])}]"


def _value(r, unit="seed") -> str:
    if r["mean"] is None:
        return "no value"
    if r.get("ci95") is None:
        return f"{_show(r['mean'])} from one {unit}, without an interval"
    if r["ci95"][0] == r["ci95"][1]:
        return f"{_show(r['mean'])} in every {unit}"
    return f"{_show(r['mean'])}, 95% interval {_ends(r['ci95'])}"


def _tested(r) -> str:
    """The same with the interval that matches the test (8.2), unless it is the 95% interval."""
    t = r.get("test_interval")
    return _value(r) + (f"; the interval that matches the test, {100 * t['level']:.3g}%, is {_ends(t['ends'])}" if t and round(t["level"], 6) != 0.95 else "")


def _pooled(r, over=()) -> str:
    """A pooled value; scenarios in which every seed gives the same value could not be pooled (8.2).
    `over`: scenarios that entered with their further streams."""
    apart = [f"{s} with {_show(v)} in every {'further stream' if s in over else 'seed'}" for s, v in r.get("constant", {}).items()]
    return _value(r) + (f" (without {', '.join(apart)})" if apart else "")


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
        how = " (plain means over the same scenarios, because at least one group is constant in at least one of them)" if a.get("plain_means") else ""
        return f"{text} Its Shapley value is {_show(points[lead])} MCC; the next is {ALL_FOUR[second]} with {_show(points[second])}, a difference of {_show(points[lead] - points[second])}{how}."
    return f"{GROUP[lead]} receives more Shapley credit than {GROUP['add' if lead == 'wd' else 'wd'].lower()}, but not robustly."


def four_shares(a, base="frozen rules") -> str:
    """The Shapley values of all four groups (8.1, 8.2), whatever the rule says."""
    whole = "values" in a  # of a synthesis

    def said(g):
        if a["shapley"][g]:
            return _pooled(a["shapley"][g])
        each = ", ".join(f"{s} {_show(v)}" for s, v in a["values"][g].items())
        return f"not pooled, because it varies in fewer than three scenarios ({each or 'none is evaluable'})"

    pooled = ", pooled by the synthesis model" if whole else ""
    text = f"Division of the difference between maintained and {base} among the operator groups (Shapley values, MCC{pooled}): "
    return text + "; ".join(f"{name} {said(g)}" for g, name in ALL_FOUR.items()) + "." + REACTIVATION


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
        text += ", in streams where maintenance itself showed no measurable gain" + ("" if h == "H3" else " in it")
    more = ""
    if where:
        text += f", {where}."
        if r.get("unseen_share"):
            more += f" In a pooled scenario without an outlying seed, up to {100 * r['unseen_share']:.1f}% of all seeds could behave differently without one having been seen."
        for arm, who in (("M-drift", "signal-timed"), ("M-per", "scheduled")):
            if r.get("losses", {}).get(arm):
                more += f" Against frozen rules, {who} maintenance made it worse in {', '.join(r['losses'][arm])}."
        return text, more
    text += "."
    for who, g in zip(("signal-timed", "scheduled"), gains or ()):  # "no measurable gain" also covers a loss (8.7)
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
    if before is not None and before["pooled"]:
        said = {None: "do not meet the rule", POSITIVE: "meet the rule in favour of single rules", NEGATIVE: "meet the rule in favour of rebuilding"}
        ends += f"; SC2 to SC5 alone {said[before['meets']]} ({_value(before['pooled'])})"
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
    value = lambda why: "no value" if why["value"] is None else f"its value is {_show(why['value'])}"
    return [f"{h}: {s} is left out ({why['why'] or why['reason']}; {value(why)})." for s, why in left.items() if isinstance(why, dict)]


def corrected(results: dict, there: dict | None, here: dict | None, of_all: dict | None = None) -> list:
    """The corrected data beside the original (end of 11.5): the estimates on the same seeds, and whether
    the tests come out alike. `there`: the tests on the corrected data; `here`: those on the original data
    with the same number of seeds; `of_all`: those with all seeds of the scenario."""
    out = []
    for h, r in results.items():
        text = f"Corrected data, {h}: {_value(r['version'])}; the same {r['original']['n']} seeds on the original data: {_value(r['original'])}."
        out.append(text + (" The sign differs." if r["sign_differs"] else ""))
    if not there or not here:
        return out + ["The corrected data have no usable run."]
    void = [w for w, t in (("the corrected data", there), ("the original data", here)) if t["void"]]
    word = lambda t, h: t["hypotheses"][h]["outcome"] or NOT_EVALUABLE
    if void:
        text = f"The tests cannot be compared: more than 10% of the seeds failed on {' and on '.join(void)}."
        for w, t in (("the corrected data", there), ("the original data", here)):
            if not t["void"]:
                text += f" On {w}: " + "; ".join(f"{h} {word(t, h)}" for h in t["hypotheses"]) + "."
        return out + [text]
    apart = [f"{h} {word(there, h)} (original: {word(here, h)})" for h in here["hypotheses"] if word(there, h) != word(here, h)]
    text = f"The same tests on the corrected data, {there['n']} seeds: pattern {there['pattern'] or 'none'} (original, {here['n']} seeds: {here['pattern'] or 'none'}). "
    out.append(text + (f"Other outcomes than on the original data with as many seeds: {'; '.join(apart)}." if apart else "Every hypothesis has the same outcome as on the original data with as many seeds."))
    if of_all and of_all["void"]:
        out.append(f"With all its seeds the scenario itself is void, because more than 10% of them failed. The comparison above rests on its first {here['planned']} seeds and gives the scenario no result.")
    elif of_all and of_all["n"] != here["n"]:
        changed = [f"{h} {word(of_all, h)} (first {here['n']}: {word(here, h)})" for h in here["hypotheses"] if word(of_all, h) != word(here, h)]
        if changed:
            out.append(f"With all {of_all['n']} seeds, the original data give other outcomes than with the first {here['n']}: {'; '.join(changed)}. That is a matter of the number of seeds, not of the labels.")
    return out


def with_corrected(primary, again, names, missing=()) -> list:
    """The synthesis with the corrected data in the place of the original ones (end of 11.5)."""

    none = "has no synthesis (fewer than three evaluable scenarios)"

    def find(syn):
        said = {None: "misses its rule", False: "misses its rule", True: "meets its rule"}
        out = {h: said.get(r["meets"], f"meets its rule ({r['meets']})") if r["pooled"] else none for h, r in (syn["directions"] | syn["equivalence"]).items()}
        d = syn["dominance"]
        share = "most of the improvement" if d["most"] else "the largest share of the improvement"
        attribution = f"gives {share} to {ALL_FOUR[d['leader']]}" if d["dominance"] else "allows no claim about the largest share"
        return out | {"The attribution": attribution if syn["directions"]["H2"]["pooled"] else none}

    def why(h, syn):
        d = syn["dominance"]
        if h != "The attribution" or d["dominance"] or not syn["directions"]["H2"]["pooled"]:
            return ""
        unmet = [UNMET[c] for c, met in d["conditions"].items() if not met] if d["leader"] else [UNMET["credit"]]
        return f" (not met: {'; '.join(unmet)})"

    one, two = find(primary), find(again)
    apart = [f"{h} {two[h]}{why(h, again)}, instead of: {one[h]}{why(h, primary)}" for h in one if one[h] != two[h]]
    never = [h for h in one if one[h] == two[h] == none]
    text = f"The synthesis with {', '.join(names)} on the corrected data: pattern {again['pattern'] or 'none'} (original: {primary['pattern'] or 'none'}). "
    if len(never) == len(one):
        text += "Neither has three evaluable scenarios for any hypothesis, so no claim rule could be applied."
    else:
        text += f"It differs: {'; '.join(apart)}." if apart else "Every claim rule that could be applied gives the same answer."
        text += f" Without a synthesis in both: {', '.join(never)}." if never else ""
    out = [text]
    if missing:
        out.append(f"No usable run on the corrected data: {', '.join(missing)}. The original data stay in this synthesis there.")
    for h, r in (again["directions"] | again["equivalence"]).items():
        out += [f"Synthesis with the corrected data, {x}" for x in left_out(h, {s: w for s, w in r["left_out"].items() if s in names})]
    return out


def over_streams(found: dict) -> list:
    """The synthesis in which the further streams stand for SC5, SC6 and SC7 (8.4)."""
    if not any(r["over streams"] for r in found.values()):
        return []
    names = sorted({s for r in found.values() for s in r["over streams"]})
    parts = [f"{h} {_pooled(r['pooled'], r['over streams'])}{_spread(r['pooled'], h)}" if r["pooled"] else f"{h}: no synthesis" for h, r in found.items()]
    said = {POSITIVE: "a positive direction", NEGATIVE: "a negative direction", None: "no direction"}
    pooled = {h: r for h, r in found.items() if r["pooled"]}
    rules = [f"{h} {said[r['meets']]}" for h, r in pooled.items() if h not in EQUIVALENCE]
    rules += [f"{h} {'within' if r['within the margin'] else 'not within'} the margin" for h, r in pooled.items() if h in EQUIVALENCE]
    out = [f"If {', '.join(names)} enter with the mean of their further streams, and with a standard error that covers the draw of the traffic: {'; '.join(parts)}."]
    if rules:
        out.append(f"By conditions 1 to 3, or by the pooled interval for equivalence, this gives: {'; '.join(rules)}. It is a sensitivity analysis and sets no headline.")
    for status, why in ((TOO_FEW, "too few further streams have a usable run"), (NOT_EVALUABLE, "the hypothesis is not evaluable on their further streams")):
        alone = [f"{h}: {', '.join(k)}" for h, r in found.items() if (k := [s for s, x in r["one stream only"].items() if x == status])]
        if alone:
            out.append(f"With their own stream only, because {why}: {'; '.join(alone)}.")
    gone = [f"{h}: {', '.join(r['left_out'])}" for h, r in found.items() if r["left_out"]]
    return out + ([f"Left out here as in the primary synthesis, where the reasons stand: {'; '.join(gone)}."] if gone else [])


def new_rows(found: dict) -> list:
    """The estimands without the rows that equal a training row (8.3)."""
    share = found.get("share of rows")
    if not share or None in (share["pre"]["all"]["mean"], share["post"]["all"]["mean"]):
        return []
    left = lambda g: " and ".join(f"{100 * share[g][k]['mean']:.1f}% of the {word}" if share[g][k]["mean"] is not None else f"none of the {word}" for k, word in (("benign", "benign rows"), ("attack", "attack rows")))
    text = f"Without the rows that equal a training row in every feature except times, {left('pre')} remain before the change, and {left('post')} after it. "
    text += "On these, with each class at the share it has among all rows, because MCC depends on that share: "
    return [text + "; ".join(f"{h} {_value(r)}" for h, r in found.items() if h != "share of rows") + ". Estimates only."]


def other_attacks(found: dict) -> list:
    """Another attack in the place of the new one (11.8), beside the scenario on the same seeds. Estimates only."""
    out = []
    for attack, r in found.items():
        if not r:
            out.append(f"With {attack} as the new attack: no usable run.")
            continue
        said = [f"{h} {_value(x['version'])} (scenario: {_value(x['original'])})" for h, x in r["hypotheses"].items()]
        apart = [h for h, x in r["hypotheses"].items() if x["sign_differs"]]
        text = f"With {attack} as the new attack, {r['hypotheses']['H1']['version']['n']} seeds: {'; '.join(said)}."
        text += f" The sign differs for {', '.join(apart)}." if apart else " No estimate changes its sign."
        out.append(text + "".join(f" {x[0].upper()}{x[1:]}." for x in sorted(set(r["blocked"].values()))))
    if any(found.values()):
        out.append("These versions share all other rows with the scenario. They are estimates and enter no synthesis.")
    return out


def further(name: str, a: dict) -> list:
    """The further streams of one scenario (11.7) beside its own tests."""
    r = a["further"]
    what = "samples of other flows from the same recorded hours" if name == NATURAL else "streams of the same design, with the benign traffic of other recorded days and other attack rows"
    out = f"Further streams: {len(r['streams'])} of {r['planned']} {what}; {sum(r['seeds'].values())} of the {r['planned'] * FURTHER_SEEDS} planned runs are usable."
    if r["without a usable run"]:
        out += f" Without any: {', '.join(r['without a usable run'])}."
    claimed = {} if a["void"] else {h: x["outcome"] for h, x in a["hypotheses"].items() if x["outcome"] in (POSITIVE, NEGATIVE, "equivalent", "superior", "inferior")}
    if not r["hypotheses"]:
        return [out] + [f"{h}, {o}, was shown on the one stream of {name}. The further streams did not confirm it (no usable run)." for h, o in claimed.items()]
    full = lambda h, x: _value(x, "stream") + (f", 90% interval {_ends(x['ci90'])}" if h in EQUIVALENCE and x["se"] else "")
    known = {h: x for h, x in r["hypotheses"].items() if x["status"] == TESTED}
    out = [out + " Mean over the streams, with an interval that covers the draw of the traffic and the seeds: " + "; ".join(f"{h} {full(h, x)}" for h, x in known.items()) + "."] if known else [out]
    out += [f"On the further streams, {h}: {x['status']}{' (' + r['blocked'][h] + ')' if h in r['blocked'] else ''}." for h, x in r["hypotheses"].items() if x["status"] != TESTED]
    if NO_RULES in r["blocked"].values() and known:
        out.append(f"On the further streams, the comparison with frozen rules is one with {NO_INITIAL}.")
    if "H5" in known and NO_MAINTENANCE in r["blocked"].values():
        out.append(f"On the further streams, {NO_MAINTENANCE}. H5 describes rules there that were mostly not maintained, and confirms nothing.")
    if "H2" in known:
        out.append(shares_there(r))
    yes, no = [h for h, o in claimed.items() if confirmed(a, h, o)], [h for h, o in claimed.items() if not confirmed(a, h, o)]
    if yes:
        out.append(f"The further streams confirm the outcome of {', '.join(yes)}.")
    for h in no:
        x = r["hypotheses"][h]
        text = f"{h}, {claimed[h]}, was shown on the one stream of {name}. The further streams "
        why, value = other_question(a, h), full(h, x) if x["status"] == TESTED else x["status"]
        text += f"cannot confirm it, because {why} ({value})." if why else f"did not confirm it ({value})."
        if reversed_by_further(a, h, claimed[h]):
            text += " They point the other way, with an interval that leaves out 0."
        elif claimed[h] == "equivalent" and x["status"] == TESTED and not any((e := g[m]["ci95"]) and e[0] > 0 for g in r["gains"].values() for m in ("mcc" if h == "H3" else "mcsc",)):
            text += " Maintenance showed no measurable gain there, so equivalence would be trivial."
        if against(a, h, claimed[h]) and claimed[h] == "equivalent":
            text += " Their 90% interval lies wholly outside the margin."
        out.append(text)
    # a result that was tested there and fell short; for the others the reason has been given above
    open_ = [h for h in no if r["hypotheses"][h]["status"] == TESTED and not against(a, h, claimed[h]) and not other_question(a, h)]
    if open_:
        out.append(f"{'' if len(open_) == len(no) else ', '.join(open_) + ': '}Not confirmed is not refuted: few streams often miss a small effect.")
    spread = [f"{h} {x['sd between streams']:.3f} and {x['sd between seeds']:.3f}" for h, x in known.items() if "sd between seeds" in x]
    if spread:
        out.append(f"Standard deviation between streams, and between the seeds of one stream: {'; '.join(spread)}. The first is a rough value, from {len(r['streams'])} streams.")
    return out


def against(a: dict, h: str, outcome) -> bool:
    """Do the further streams speak against an outcome, and not only fail to confirm it?"""
    r = a["further"]["hypotheses"].get(h)
    if outcome != "equivalent":
        return reversed_by_further(a, h, outcome)
    margin = EQUIVALENCE[h][0]
    return bool(r and r["status"] == TESTED and r["ci90"] and (r["ci90"][0] >= margin or r["ci90"][1] <= -margin))


def shares_there(r, of="") -> str:
    """The division among the operator groups on the further streams. They confirm the recovery and the order of
    withdrawal and addition, not the rule of dominance (8.7); so the four shares are shown."""
    phi = r["attribution"]["shapley"]
    said = "; ".join(f"{name} {_value(phi[g], 'stream')}" for g, name in ALL_FOUR.items())
    return f"Division among the operator groups on the further streams{of} (Shapley values, MCC, mean over the streams): {said}."


def dominance_there(dom, name, r) -> str:
    """What the further streams of a scenario say about a claim of dominance, beyond what they have to confirm."""
    phi, lead = r["attribution"]["shapley"], dom["leader"]
    points = {g: x["mean"] for g, x in phi.items()}
    group, top = ALL_FOUR[lead], max(points, key=points.get)
    text = shares_there(r, f" of {name}")
    if not leads(points, lead):
        return text + (f" There the largest share is that of {ALL_FOUR[top]}, not of {group}." if top != lead else f" There {group} shares the largest value with another group.")
    ends = r["attribution"]["above_half"][lead]["ci95"]
    if dom["most"] and not (ends and ends[0] > 0):
        return text + f" There, too, {group} has the largest share, but not measurably more than half."
    return text + f" There, too, {group} has the largest share{', and measurably more than half' if dom['most'] else ''}."


def early_check(verdict, values: dict) -> list:
    """The early check beside the main results, whatever it said (10.1)."""
    out = [f"The early check gave the verdict: {verdict}."]
    for name, r in values.items():
        text = f"{name}: extra loss after the change {_value(r['H1'])}, over {r['H1']['n']} seeds"
        share = r["F, coverage pre"]["mean"]  # below 1% the rules were never put to the test (8.2)
        out.append(text + (f"; before it, the frozen rules decided {100 * share:.1f}% of the rows." if share is not None else "."))
    return out


NOTHING = {"mcc": {"mean": None, "ci95": None}}  # a contrast that no run could give


def beside(e) -> list:
    """What stands beside the sentences of one scenario: coverage, rebuild, forest, power."""
    base = NO_INITIAL if NO_RULES in e["tests"]["blocked"].values() else "frozen rules"
    share = e["arms"]["M-drift"]["numbers"].get("regions/post/coverage", {"mean": None})["mean"]
    out = [f"With signal-timed maintenance, rules decided {100 * share:.1f}% of the rows after the change."] if share is not None else []
    out.append(
        f"Cost of rule authority after the change, the detector alone minus {base}, MCC: {_value(e['secondary'].get('N - F', NOTHING)['mcc'])}. "
        "Only the difference between after and before (H1) is the cost of staleness."
    )
    for m, what in (("mcc", "MCC"), ("mcsc", "class-balanced correct rule coverage")):
        gains = [f"{who} {_value(e['tests']['gains'][a][m])}" for a, who in (("M-drift", "timed by the signal"), ("M-per", "on a schedule"))]
        out.append(f"Gain of maintenance over {base}, {what}: {'; '.join(gains)}.")
    if e["tests"]["n"]:
        out.append(four_shares(e["tests"]["attribution"], base))
        out.append(f"Withdrawal as the only group minus addition as the only group, MCC: {_value(e['tests']['attribution']['wd_minus_add_alone'])}.")
    out += new_rows(e["secondary"].get("the estimands on rows unlike any training row", {}))
    r = e["secondary"].get("M-drift - M-reb", NOTHING)["mcc"]
    if NO_MAINTENANCE in e["tests"]["blocked"].values():
        out.append(f"Single rules maintained against the whole layer rebuilt: not evaluable, {NO_MAINTENANCE}.")
    else:
        out.append(f"Single rules maintained against the whole layer rebuilt, MCC: {_value(r)} (an estimate, not adjusted).")
    if "forest" in e:
        out += [forest(a, e["forest"][f"{a} - ARF, post"]) for a in ("N", "M-drift") if f"{a} - ARF, post" in e["forest"]]
        out.append("Late labels are a known handicap for a forest with drift detectors.")
    if "corrected" in e:
        out += corrected(e["corrected"], e["tests on the corrected data"], e["tests on the original data, as many seeds"], e["tests"])
    out += other_attacks(e.get("other attacks", {}))
    if e["underpowered"]:
        out.append("H3 was declared underpowered before the results were opened.")
    if e["failed_seeds"]:
        out.append(f"{len(e['failed_seeds'])} seeds had a failure; they are listed in the results.")
    return out


def forest(arm, r) -> str:
    who, value = {"N": "The detector alone", "M-drift": "The maintained hybrid"}[arm], f"{_value(r)}; {r['n']} seeds, an estimate without a test"
    if r["ci95"] and r["ci95"][0] > 0:
        return f"{who} detected better than an adaptive random forest with default settings ({value})."
    if r["ci95"] and r["ci95"][1] < 0:
        return f"{who} detected worse than an adaptive random forest with default settings ({value})."
    return f"{who} against an adaptive random forest with default settings: no difference was established ({value})."


# ------------------------------------------------------------------ one scenario
def scenario(name: str, a: dict) -> list:
    where = f"{name}, {'natural traffic' if name == NATURAL else 'a constructed stream'} from {DATASET[name]}"
    out = [f"Data: {where}; {a['n']} seeds" + (f", {a['excluded']} of the {a['planned']} planned excluded after a failure." if a.get("excluded") else ".")]
    if name == "SC1":
        out.append("This scenario is exploratory. It cannot set a headline.")
    h = a["hypotheses"]
    if a["void"]:
        out.append("More than 10% of the seeds failed. The tests are void, and the scenario is described only.")
        return out + (further(name, a) if "further" in a else [])
    if a["pattern"]:
        out.append(
            f"Pattern {a['pattern']}. "
            + core(a["pattern"], h["H1"]["outcome"], h["HR"]["outcome"], h["H5"]["outcome"], _tested(h["H5"]))
        )
        if a["pattern"] in "CDE" and h["H5"]["outcome"]:
            out.append(hybrid_against_detector(h["H5"]["outcome"], _tested(h["H5"])))
        if a["pattern"] == "E":
            out.append(DIVIDES)
    no_rules = NO_RULES in a["blocked"].values()
    base = NO_INITIAL if no_rules else "frozen rules"
    if not a["pattern"]:
        out.append("No core pattern is assigned: " + "; ".join(sorted({f"{x}" for x in a["blocked"].values()})) + ".")
        for k in ("H1", "HR", "H5"):
            if h[k]["outcome"]:
                over = f", over {base}" if k == "HR" else ""
                out.append(f"{k}: {h[k]['outcome']}{over} ({_tested(h[k])}).")
    out.append("Every tested hypothesis: " + "; ".join(f"{k} {r['outcome']}, {_tested(r)}" for k, r in h.items() if r["outcome"]) + ".")
    for k, r in h.items():
        if r["reason"]:
            out.append(f"{k} is not evaluable: {r['reason']}. The estimate is {_value(r)}, without a test.")
        elif r["status"] == "degenerate":
            out.append(f"{k} is degenerate: every seed gives {_show(r['constant'])}.")
    if h["H2"]["outcome"]:
        tail = f", over {base}" if no_rules else ""
        out.append(attribution(a["attribution"], base) + (f" (The comparison is{tail.replace(',', '')}.)" if no_rules and not a["attribution"]["dominance"] else ""))
        out.append(coverage_attribution(h["H2m"]["outcome"], tail))
    said = {k: timing(k, h[k], [a["gains"][x][m] for x in ("M-drift", "M-per")]) for k, m in (("H3", "mcc"), ("H3m", "mcsc")) if h[k]["outcome"]}
    out += both_timings(said, h["H3"]["outcome"] != h["H3m"]["outcome"])
    if NO_MAINTENANCE in a["blocked"].values() and h["H5"]["outcome"]:
        out.append(UNMAINTAINED)
    if "further" in a:
        out += further(name, a)
    return out + [RATES, SINGLE] + whole_study(a) + [SCOPE]


def whole_study(a) -> list:
    """Which results of a scenario also hold after Holm over all confirmatory scenarios (8.2)."""
    if "across" not in a:
        return []
    own = [h for h, r in a["hypotheses"].items() if r.get("holm", {}).get("rejected") and r["outcome"]]
    still = [h for h in own if a["across"][h]["rejected"]]
    lost = [h for h in own if h not in still]
    text = "Adjusted over all six confirmatory scenarios as well, family by family, "
    text += f"these results still hold: {', '.join(still)}" if still else "no test of this scenario rejects"
    text += f"; no longer: {', '.join(lost)}." if lost and still else "."
    labels = [f"{h} {a['hypotheses'][h]['outcome']}" for h in EQUIVALENCE if a["hypotheses"][h]["outcome"] in ("superior", "inferior")]
    return [text + (f" Outside this adjustment, because it is a label from an interval and no test of its own: {', '.join(labels)}." if labels else "")]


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
    order = ", as far as the recovery and the order of withdrawal and addition go" if "dominance" in claims else ""  # (8.7)
    if wide:  # the first dataset is named only if SC2 to SC5 meet the rule as well (8.7)
        text += f"; also on constructed streams from {OLD}, and from" if alike else "; also on constructed streams from"
        text += f" {DATASET[SECOND[0]]}, there confirmed on further streams{order}"
    if natural:
        text += f"; also in the natural traffic of {DATASET[NATURAL]}, there confirmed on other samples of the same weeks{order}"
    if wide or natural:
        text += f"; each scenario on {OLD} is one stream"
    if not alike:
        text += f"; {ONLY_WITH}"
    return text


def pooled_values(syn, title) -> str:
    """Every estimand of a synthesis with its interval, whether or not it meets its rule (8.2)."""
    parts = []
    for h, r in (syn["directions"] | syn["equivalence"]).items():
        said = {True: "meets its rule", False: "misses its rule", None: "misses its rule"}.get(r["meets"], f"meets its rule ({r['meets']})")
        parts.append(f"{h} {said}, {_pooled(r['pooled'])}{_spread(r['pooled'], h)}" if r["pooled"] else f"{h}: no synthesis, fewer than three evaluable scenarios")
    return f"{title}: pattern {syn['pattern'] or 'none'}; " + "; ".join(parts) + "."


def _spread(r, h) -> str:
    """How far the scenarios differ (8.4), and for equivalence the interval that its rule uses."""
    text = f", 90% interval {_ends(r['ci90'])}, which its rule uses" if h in EQUIVALENCE else ""
    text += f" [between scenarios: tau {r['tau2'] ** 0.5:.3f}, I2 {100 * r['i2']:.0f}%"
    return text + (f", 95% prediction interval {_ends(r['prediction95'])}]" if r["prediction95"] else "]")


def why_missed(e) -> str:
    """Why an equivalence rule was missed (8.4)."""
    why = []
    if not e["conditions"][0]:
        why.append("the 90% interval of the synthesis leaves the margin")
    if e["outside"]:
        why.append(f"the estimate leaves the margin, or its 90% interval twice the margin, in {', '.join(e['outside'])}")
    if e["directional"]:
        why.append(f"one of the two was better by its own test in {', '.join(e['directional'])}")
    return "; ".join(why)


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
        out.append(f"In {', '.join(idle)}, in more than half of the seeds, the drift signal led to no maintenance after the change. H5 is in the pooled value, but describes rules there that were mostly not maintained after the boundary.")
    without = [s for s in d["HR"]["scenarios"] if NO_RULES in scenarios[s]["blocked"].values()]
    if without:
        out.append(f"In {', '.join(without)}, the comparison with frozen rules is one with {NO_INITIAL}.")
    if meets["H2"]:
        dom = primary["dominance"]
        claims = ["HR", "H2", "dominance"] if dom["dominance"] else ["H2"]
        out.append(f"{attribution(dom)} This holds {scope(claims, primary, before)}.")
        if dom["dominance"]:
            goes = lambda key: all(x["wider"].get(key) for x in (d["HR"], d["H2"], dom))
            named = (SECOND if goes("second dataset") else ()) + ((NATURAL,) if goes("natural") else ())
            out += [dominance_there(dom, s, scenarios[s]["further"]) for s in named]
    else:
        out.append(f"Withdrawal against addition, in Shapley credit for MCC, is heterogeneous or inconclusive ({pooled('H2')}). The attribution to operator groups is reported as estimated.")
    out.append(four_shares(primary["dominance"]))
    if meets["H2m"]:
        out.append(f"{coverage_attribution(meets['H2m'])} This holds {scope(['H2m'], primary, before)}.")
    else:
        out.append(f"In terms of class-balanced correct rule coverage, withdrawal against addition is heterogeneous or inconclusive ({pooled('H2m')}).")
    said = {}
    for h in EQUIVALENCE:
        e, more = primary["equivalence"][h], ""
        margin = f"±{EQUIVALENCE[h][0]:.2f} {'MCC' if h == 'H3' else 'in class-balanced correct rule coverage'}"
        if e["meets"]:
            text, more = timing(h, {"outcome": "equivalent"} | {k: e[k] for k in ("no_gain_anywhere", "unseen_share", "losses")}, where=scope([h], primary, before))
            for key, words in (("not_equivalent_alone", "Not equivalent on their own"), ("trivial", "Trivial, because maintenance showed no measurable gain there"),
                               ("seed_dependent", "Equivalent on average, but seed-dependent")):  # fmt: skip
                if e[key]:
                    more += f" {words}: {', '.join(e[key])}."
        elif e["pooled"]:
            text = f"Whether signal-timed and scheduled maintenance are equivalent within {margin} is heterogeneous or inconclusive ({_show(e['pooled']['mean'])}, 90% interval {_ends(e['pooled']['ci90'])}: {why_missed(e)})."
        else:
            text = f"Whether signal-timed and scheduled maintenance are equivalent within {margin} has no synthesis: fewer than three evaluable scenarios."
        said[h] = (text, more)
    out += both_timings(said, primary["equivalence"]["H3"]["meets"] != primary["equivalence"]["H3m"]["meets"])
    for h in d:
        for s in d[h]["wider"].get("same sign only", []):
            out.append(f"{h}: {s} pointed the same way but did not establish it.")
    for h, r in (d | primary["equivalence"]).items():
        for s in r["wider"].get("not confirmed", []):
            why = other_question(scenarios[s], h)
            out.append(f"{h}: {s} showed it on its own stream, but its further streams {'cannot confirm it, because ' + why if why else 'did not confirm it'}. No wider claim rests on it.")
        for s in r["wider"].get("reversed", []):
            why = other_question(scenarios[s], h)
            text = f"{h}: the further streams of {s} point the other way, with an interval that leaves out 0. "
            out.append(text + (f"But {why}, so they answer another question." if why else "This stands against the claim."))
    for h, r in (d | primary["equivalence"]).items():
        out += left_out(h, r["left_out"])
    out.append(pooled_values(primary, "All pooled scenarios"))
    out.append(pooled_values(before, "SC2 to SC5 alone"))
    out.append("The intervals of the synthesis are not adjusted across estimands. The prediction intervals rest on few scenarios and are wide.")
    if any("; also " in x for x in out):
        out.append("Wider wording rests on the tests of single scenarios. " + SINGLE)
    return out + [SCOPE]
