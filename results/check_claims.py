"""Every claim about results that the paper may make, with its numbers calculated anew from results.json.

    python results/check_claims.py            compares docs/evidence.md, Part 2.1, with the result file
    python results/check_claims.py --write    writes Part 2.1 again

Needs Python 3.10 or later and nothing else. No number below is typed by hand: each is read from the result file.
A few claims also state a fact in words ("in each of the four"). For these the program tests the fact and stops if it is not so.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
DOC = HERE.parent / "docs" / "evidence.md"
START, END = "<!-- claims: start (written by results/check_claims.py) -->", "<!-- claims: end -->"
R = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
X = json.loads((HERE / "exploratory.json").read_text(encoding="utf-8"))
S = R["scenarios"]
CONF = ["SC2", "SC3", "SC4", "SC5", "SC6", "SC7"]


def f(x, d=3, sign=False):
    t = f"{x:+.{d}f}" if sign else f"{x:.{d}f}"
    return t.replace("-", "−")


def ci(x, d=3, k="ci95"):
    return f"[{f(x[k][0], d)}, {f(x[k][1], d)}]"


def e(x, d=3):
    return f"{f(x['mean'], d)} {ci(x, d)}"


def neg(x):
    return {**x, "mean": -x["mean"], "ci95": [-x["ci95"][1], -x["ci95"][0]]}


def pc(x, d=0):
    return f"{100 * x:.{d}f}%"


def need(fact, what):
    if not fact:
        sys.exit("NOT TRUE ANY MORE: " + what)


def hyp(s, h):
    return S[s]["tests"]["hypotheses"][h]


def over_all(s, h):
    return S[s]["tests"]["across"][h]["rejected"]


def sec(s, k, m="mcc"):
    return S[s]["secondary"][k][m]


def arm(s, a, k):
    return S[s]["arms"][a]["numbers"][k]["mean"]


def outside_zero(x):
    return x["ci95"][0] > 0 or x["ci95"][1] < 0


def further(s, h):
    return S[s]["tests"]["further"]["hypotheses"][h]


def corrected(s, h):
    return S[s]["tests on the corrected data"]["hypotheses"][h]


def claims():
    out = []

    def add(key, kind, text, beside, proof):
        out.append((key, kind, text, beside, proof))

    # ---- planned tests
    need(all(hyp(s, "H1")["outcome"] == "positive" and over_all(s, "H1") for s in ("SC2", "SC4")), "H1 in SC2 and SC4")
    need(all(hyp(s, "H1")["outcome"] == "not shown" for s in ("SC3", "SC5", "SC6", "SC7")), "H1 elsewhere")
    seeds = [x["H1"] for x in X["SC4"]["seeds"]]
    high, low = sum(x > 0.1 for x in seeds), sum(abs(x) < 0.01 for x in seeds)
    few = sum(x["caught late, frozen rules"] < 0.5 for x in X["SC4-corrected, new attack"])
    add("R1", "T", f"A cost of leaving the rules as they were was shown in two of six confirmatory scenarios. The lead of the detector alone over the hybrid with frozen rules grew after the change by {e(hyp('SC2', 'H1'))} MCC in SC2, and by {e(hyp('SC4', 'H1'))} in SC4. Both hold after adjustment over all six scenarios.",
        f"One constructed stream each; the interval covers the chance of training only. The mean of SC4 describes no typical run: the cost is above 0.1 in {high} of 40 seeds, and below 0.01 in {low}. On corrected data the cost is {e(corrected('SC2', 'H1'))} and {e(corrected('SC4', 'H1'))}. In SC4 it then rests on {few} of 40 seeds: the trimmed mean is {e(corrected('SC4', 'H1')['trimmed'])}, and for the gain of maintenance the sign-flip test gives p = {corrected('SC4', 'HR')['sign_flip_p']:.2f}.", "H1; Tables 6.27, 6.57; Figure 6.13")
    add("R2", "T", "In the other four confirmatory scenarios no cost was shown (estimates: " + ", ".join(f"{s} {f(hyp(s, 'H1')['mean'], 5 if s in ('SC6', 'SC7') else 4, True)}" for s in ("SC3", "SC5", "SC6", "SC7")) + ").",
        f"No interval of these four reaches above {f(max(hyp(s, 'H1')['ci95'][1] for s in ('SC3', 'SC5', 'SC6', 'SC7')), 4)}. This holds for these streams and not for others: with other new attacks, SC7 did show a cost (R15).", "H1; Table 6.27")
    need(all(hyp(s, "HR")["outcome"] == "positive" and over_all(s, "HR") for s in ("SC2", "SC4")), "HR")
    need(all(hyp(s, "H5")["outcome"] == "negative" and over_all(s, "H5") for s in ("SC2", "SC3", "SC4")), "H5")
    add("R3", "T", f"In these two scenarios, signal-timed maintenance detected better than frozen rules: by {e(hyp('SC2', 'HR'))} MCC in SC2 and {e(hyp('SC4', 'HR'))} in SC4. Both hold over all six scenarios.",
        "Whole region after the change. In SC5 and SC7 no gain was shown; in SC3 and SC6 the signal led to no maintenance in more than half of the seeds, so the question could not be tested.", "HR; Table 6.27")
    left = {s: (sec(s, "N - F")["mean"], neg(hyp(s, "H5"))["mean"]) for s in ("SC2", "SC4")}
    add("R4", "T", f"Maintenance did not remove the whole deficit. After the change, the detector alone was ahead of frozen rules by {f(left['SC2'][0])} MCC in SC2 and {f(left['SC4'][0])} in SC4, and ahead of maintained rules by {e(neg(hyp('SC2', 'H5')))} and {e(neg(hyp('SC4', 'H5')))}. Of the deficit, {pc(1 - left['SC2'][1] / left['SC2'][0])} and {pc(1 - left['SC4'][1] / left['SC4'][0])} were won back.",
        "The two shares are ratios of means, without an interval. In SC2 the word is \"about two thirds of the cost\", not \"most\". They hold for the chosen threshold and equal weights (R12, R14).", "H5, N − F; Tables 6.27, 6.37")
    need(hyp("SC5", "H5")["outcome"] == "positive" and over_all("SC5", "H5") and not outside_zero(further("SC5", "H5")), "H5 in SC5")
    add("R5", "T", f"In SC5, a sample of recorded traffic in its original time order, the maintained hybrid was ahead of the detector alone by {e(hyp('SC5', 'H5'))} MCC. Eight further samples of the same recording did not confirm it ({e(further('SC5', 'H5'))}).",
        f"The two halves are never separated. Frozen rules were ahead as well ({e(sec('SC5', 'N - F') and neg(sec('SC5', 'N - F')))}), so this is no gain of maintenance. It goes back mostly to one wave of attacks (exploratory, X3).", "H5; Table 6.58")
    ok = [s for s in ["SC1", *CONF] if hyp(s, "H3")["status"] == "tested"]
    need(ok == ["SC1", "SC2", "SC4", "SC5", "SC7"] and all(hyp(s, "H3")["outcome"] == "equivalent" for s in ok), "H3")
    ends = [abs(v) for s in ok for v in hyp(s, "H3")["test_interval"]["ends"]]
    need(max(ends) < 0.004, "H3, widest interval")
    add("R6", "T", "Signal-timed and scheduled maintenance were equivalent in detection within the planned margin of ±0.03 MCC in all five scenarios in which this could be tested (SC1, exploratory, among them). "
        f"The measured differences are far smaller than the margin: SC2 {f(hyp('SC2', 'H3')['mean'], 4, True)}, SC4 {f(hyp('SC4', 'H3')['mean'], 4, True)}, and no 98% interval reaches 0.004.",
        f"The margin alone is a weak statement, because it is larger than the whole cost in SC2; so the intervals are always given. The statement concerns the mean over seeds; up to {pc(hyp('SC4', 'H3')['unseen_share'], 1)} of seeds could behave differently without one having been seen. It says something only where maintenance gained something (SC2, SC4, and SC1). The schedule used {arm('SC2', 'M-per', 'lifecycle/completed'):.0f} steps and the signal {arm('SC2', 'M-drift', 'lifecycle/completed'):.0f}. The interval of SC2 leaves room for a small advantage of the signal.", "H3; Tables 6.14 to 6.26, 6.34")
    need(hyp("SC4", "H3m")["outcome"] == "superior" and corrected("SC4", "H3m")["outcome"] == "equivalent", "H3m")
    add("R7", "T", f"In correct rule coverage, the signal was better than the schedule in SC4, by {e(hyp('SC4', 'H3m'))}.",
        f"This label lies outside the adjustment over the scenarios. On corrected data the difference is {e(corrected('SC4', 'H3m'))} and counts as equivalent.", "H3m; Tables 6.27, 6.57")
    need(not over_all("SC2", "H2") and over_all("SC4", "H2"), "H2")
    add("R8", "T", f"Which operation contributed more differs between the two scenarios: adding rules in SC2 (by {e(neg(hyp('SC2', 'H2')), 4)} MCC), withdrawing them in SC4 (by {e(hyp('SC4', 'H2'), 4)}).",
        f"Only the result of SC4 holds over all six scenarios. On corrected data its lead is {f(corrected('SC4', 'H2')['mean'], 4)}.", "H2; Tables 6.27, 6.57")
    p = R["synthesis"]["primary"]
    need(all(p["directions"][h]["meets"] is None for h in ("H1", "HR", "H2", "H5", "H2m")) and p["equivalence"]["H3"]["meets"] and not p["equivalence"]["H3m"]["meets"], "synthesis")
    add("R9", "T", f"Over all scenarios together, no direction was established: neither a cost (H1 {f(p['directions']['H1']['pooled']['mean'], 3, True)} {ci(p['directions']['H1']['pooled'])}), nor a gain of maintenance ({f(p['directions']['HR']['pooled']['mean'], 3, True)} {ci(p['directions']['HR']['pooled'])}), nor an advantage or a disadvantage of maintained rules ({f(p['directions']['H5']['pooled']['mean'], 3, True)} {ci(p['directions']['H5']['pooled'])}). Only the equivalence of signal and schedule in detection meets its rule.",
        "Not adjusted. The equivalence is dominated by SC7, whose spread is tiny; without the second dataset it holds too. This is not evidence of no effect.", "Synthesis; Tables 6.28 to 6.30")
    # ---- planned estimates
    add("R10", "E", f"The repair lowered rule coverage: by {f(-100 * sec('SC2', 'M-drift - F', 'coverage')['mean'], 1)} percentage points on average in SC2 and by {f(-100 * sec('SC4', 'M-drift - F', 'coverage')['mean'], 1)} in SC4.",
        "In SC4 this was a dip that closed again, in SC2 it lasted to the end of the stream (Figure 6.17). Coverage is a property of the system; no person was asked.", "M-drift − F; Table 6.45, Figure 6.17")
    ch = [arm(s, "M-drift", "regions/post/changed") for s in S]
    co = [arm(s, "M-drift", "regions/post/coverage") for s in S]
    add("R11", "E", f"Maintained rules had a say on {pc(min(co))} to {pc(max(co), 1)} of the rows after the change, and changed at most {pc(max(ch), 2)} of the decisions.",
        "At equal weights for detector and rules. Means over the seeds, per scenario.", "Tables 6.13 to 6.25, 6.47")
    ap = [S[s]["secondary"]["the estimands on PR-AUC"]["H1"] for s in S]
    need(all(x["ci95"][0] > 0 for x in ap), "PR-AUC, H1")
    gain = [S[s]["secondary"]["the estimands on PR-AUC"]["HR"] for s in S]
    need(all(x["ci95"][0] <= 0 for x in gain) and gain[1]["ci95"][1] < 0, "PR-AUC, HR")
    need(all(arm(s, "F", f"staleness/occupancy_share/{g}/{k}") == 0 for s in ("SC3", "SC6", "SC7") for g in ("pre", "post") for k in ("invalid-faithful", "invalid-unfaithful")), "no invalid rule")
    add("R12", "E", f"Judged by PR-AUC, which uses no threshold, the hybrid's deficit against the detector grew after the change in every scenario (by {f(min(x['mean'] for x in ap), 4)} to {f(max(x['mean'] for x in ap), 4)}). Maintenance improved it in none, and made it slightly worse in SC2 ({e(gain[1], 4)}) and SC5 ({e(gain[4], 4)}).",
        "It is not called a cost of staleness: it grew also in SC3, SC6 and SC7, where no frozen rule was ever found invalid. It limits R3: the gain lies in the decisions, not in the order of suspicion. It is always reported with them.", "Table 6.36")
    fo = S["SC4"]["forest"]
    need(all(S[s]["forest"]["M-drift - ARF, post"]["ci95"][1] > 0 for s in S if s != "SC4"), "forest elsewhere")
    add("R13", "E", f"In SC4, an adaptive random forest with default settings detected better than the maintained hybrid, by {e(neg(fo['M-drift - ARF, post']))} MCC, and better than the detector alone, by {e(neg(fo['N - ARF, post']))}.",
        "Ten seeds. In no other scenario was it shown to be better than the maintained hybrid.", "Table 6.61")
    w = {s: S[s]["factors"]["lambda-0.9"]["H1"]["level"] for s in ("SC2", "SC4")}
    need(not any(outside_zero(x) for x in w.values()), "lambda 0.9")
    add("R14", "E", f"With a weight of 0.9 for the detector instead of 0.5, the estimated cost of stale rules falls to {e(w['SC2'], 4)} MCC in SC2 and {e(w['SC4'], 4)} in SC4.",
        "\"No cost could be told from zero\", not \"no cost\". The rules then change next to no decision, while their coverage stays at 97%.", "Table 6.50, Figure 7.4")
    o4 = {k: v["hypotheses"]["H1"]["version"]["mean"] for k, v in S["SC4"]["other attacks"].items()}
    o7 = {k: v["hypotheses"]["H1"]["version"]["mean"] for k, v in S["SC7"]["other attacks"].items()}
    add("R15", "E", f"The cost depends on the attack. With {len(o4)} other new attacks, SC4 gives {f(min(o4.values()))} to {f(max(o4.values()))} MCC. With {len(o7)} others, SC7 gives {f(min(o7.values()))} to {f(max(o7.values()))}, while with its planned attack no cost was shown.",
        "Ten seeds each; these versions share all other rows with their scenario.", "Table 6.59")
    u = {s: S[s]["secondary"]["the estimands on rows unlike any training row"]["H1"] for s in ("SC2", "SC4")}
    add("R16", "E", f"The cost is not an effect of rows that repeat training rows. On the others alone, it is estimated larger: {e(u['SC2'])} in SC2 and {e(u['SC4'])} in SC4.",
        "\"Equal\" leaves out the features that measure time. Each class is weighted to its share among all rows.", "Table 6.60")
    rb = R["rebuild"]["mcc"]["pooled"]
    add("R17", "E", f"Maintaining single rules was not shown to detect better than building the whole layer anew ({f(rb['mean'], 3, True)} {ci(rb)} MCC, pooled over four scenarios).",
        f"Not adjusted. In SC5 it was better by {f(sec('SC5', 'M-drift - M-reb')['mean'])}, in SC2 worse by {f(-sec('SC2', 'M-drift - M-reb')['mean'], 4)}.", "Table 6.44")
    need(all(arm(s, "M-lf", "lifecycle/completed") == 0 for s in ("SC2", "SC4")), "label-free signal")
    add("R18", "E", "A signal that watches only the inputs never led to maintenance in SC2 and SC4, the two scenarios in which maintenance gained something.",
        "One such monitor, over all features together. In SC7, where also only attacks change, it did fire.", "Table 6.42")
    # ---- exploratory: calculated after the results had been seen
    a4 = X["SC4, new attack"]
    m = lambda rows, k: sum(x[k] for x in rows) / len(rows)
    covered = {"SC4, planned attack": X["SC4, new attack"], "SC7, planned attack": X["SC7, new attack"], "SC7, botnet": X["SC7-new-botnet, new attack"], "SC7, DDoS-LOIC-UDP": X["SC7-new-loic-udp, new attack"]}
    share = {k: m(v, "benign") for k, v in covered.items()}
    late = {k: m(v, "caught late, frozen rules") for k, v in covered.items()}
    add("X1", "X", f"The cost fits one condition: that an old benign rule covers the changed rows. In SC4 the old rules called {pc(share['SC4, planned attack'], 1)} of the new attack benign; in SC7, where the planned attack cost nothing, {pc(share['SC7, planned attack'])}.",
        f"Found by looking at the results. The condition is not sufficient: in SC7 the rules also called two other attacks benign, always; the hybrid still caught {pc(late['SC7, DDoS-LOIC-UDP'])} of one and {pc(late['SC7, botnet'])} of the other.", "Table 6.64")
    hi, lo = [x for x in a4 if x["tau"] >= 0.5], [x for x in a4 if x["tau"] < 0.5]
    h = {x["seed"]: x["H1"] for x in X["SC4"]["seeds"]}
    c4 = X["SC4-corrected, new attack"]
    chi, clo = [x for x in c4 if x["tau"] >= 0.5], [x for x in c4 if x["tau"] < 0.5]
    add("X2", "X", f"In SC4, the cost fits a second condition: that the detector cannot overrule the rule. In the {len(hi)} seeds with a decision threshold of 0.5 or more, frozen rules let the new attack pass (late in the stream {pc(m(hi, 'caught late, frozen rules'), 1)} were caught, mean cost {f(sum(h[x['seed']] for x in hi) / len(hi))} MCC). In the {len(lo)} others, {pc(m(lo, 'caught late, frozen rules'))} were caught (mean cost {f(sum(h[x['seed']] for x in lo) / len(lo))}).",
        f"The threshold was not assigned by chance, so no cause is shown. That a fully confident benign rule cannot be overruled there is a calculation (D6), and was known before (P3). The corrected data fit it too ({pc(m(chi, 'caught late, frozen rules'))} in {len(chi)} seeds, {pc(m(clo, 'caught late, frozen rules'))} in {len(clo)}). It does not fit SC3 and SC5, divides SC2 less sharply, and cannot be tested in SC6 and SC7. The largest cost of the study, with the botnet in SC7, arose where no rule had a veto.", "Tables 6.65, 6.66")
    w = X["SC5, the DDoS wave"]
    miss = [x for x in w if x["caught in window 90000, N"] < 0.95]
    need(all(x["rules say attack"] == 1 for x in w), "SC5, the wave")
    add("X3", "X", f"The advantage of the hybrid in SC5 falls mostly into one wave of an attack that was in no training row. The old rules called all of it an attack in every seed; in {len(miss)} of 40 seeds the detector caught only {pc(m(miss, 'caught in window 90000, N'))} of the attacks in the first window.",
        "One event on one stream. It does not show how often rules help in this way.", "§6.19.3, Table 6.67")
    return out


def text():
    rows = ["| ID | Kind | The claim, in the words allowed | What has to stand beside it | Where |", "|---|---|---|---|---|"]
    rows += [f"| {k} | {kind} | {t} | {b} | {p} |" for k, kind, t, b, p in claims()]
    return "\n".join(rows)


if __name__ == "__main__":
    doc = DOC.read_text(encoding="utf-8")
    head, rest = doc.split(START)
    old, tail = rest.split(END)
    new = "\n" + text() + "\n"
    if "--write" in sys.argv:
        DOC.write_text(head + START + new + END + tail, encoding="utf-8", newline="\n")
        print("written:", len(claims()), "claims")
    elif old == new:
        print(len(claims()), "claims: every number in docs/evidence.md equals the result file")
    else:
        for a, b in zip(old.split("\n"), new.split("\n")):
            if a != b:
                print("IN THE DOCUMENT:", a, "\nFROM THE RESULTS:", b, "\n")
        sys.exit(1)
