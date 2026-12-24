"""The analysis on made-up tables of seed results (protocol 8, 9)."""
import numpy as np
import pytest

from rulelayer import analysis, blinded, claims
from rulelayer.analysis import NEGATIVE, NOT_SHOWN, POSITIVE, POOLED
from rulelayer.outcomes import DETECTION, EXPLANATION
from rulelayer.settings import COALITIONS, CORE_ARMS, coalition_name

ARMS = list(CORE_ARMS)


def table(rng, n=40, sd=0.04, stale=0.0, groups=None, per=None, neural=0.0, mcsc=None, per_mcsc=0.0):
    """Seed results with chosen true effects. `stale`: post cost of frozen rules; `groups`: gain of
    each operator group over F (additive); `per`: gain of M-per over F; `neural`: N minus M-drift."""
    groups, mcsc = groups or {}, mcsc or {}
    noise = lambda: rng.normal(0, sd / np.sqrt(2), n)
    base, out = 0.8 + rng.normal(0, 0.05, n), {}
    gain = {coalition_name(c): sum(groups.get(g, 0) for g in c) for c in COALITIONS}
    cover = {coalition_name(c): sum(mcsc.get(g, 0) for g in c) for c in COALITIONS}
    full, full_m = gain["M-drift"], cover["M-drift"]
    gain |= {"M-per": full if per is None else per, "N": full + neural if stale == 0 else stale}
    cover |= {"M-per": full_m + per_mcsc, "N": 0.0}
    for arm in ARMS:
        c = {f"{m} {g}": base + noise() for g in ("pre", "post") for m in DETECTION + EXPLANATION}
        for m in ("mcc", "ap"):
            c[f"{m} post"] = c[f"{m} post"] + gain.get(arm, full)
        c["mcsc post"] = c["mcsc post"] + cover.get(arm, full_m)
        c |= {"completed": np.full(n, 3.0), "maintained": np.full(n, 2.0), "churn": np.full(n, 0.1),
              "compatibility": np.full(n, 0.9), "empty post": np.zeros(n)}  # fmt: skip
        out[arm] = c
    return out


def rng(seed=0):
    return np.random.default_rng(seed)


# ---------------------------------------------------------------- null and planted effects
def test_copies_of_one_arm_give_no_finding():
    """The null construction of protocol 9: every arm is a copy of one arm."""
    t = table(rng())
    one = analysis.analyse({a: t["F"] for a in ARMS})
    for h, r in one["hypotheses"].items():
        assert r["mean"] == 0 and r["status"] == "degenerate"
        assert r["outcome"] == ("equivalent" if h in analysis.EQUIVALENCE else NOT_SHOWN)
    assert one["pattern"] == "C" and one["attribution"]["leader"] is None
    text = " ".join(claims.scenario("SC3", one))
    assert "did not measurably cost" in text and "no measurable difference" in text
    many = analysis.programme({s: one for s in POOLED})["primary"]
    assert many["pattern"] is None and all(d["meets"] is None for d in many["directions"].values())


def test_noise_alone_is_rarely_called_a_finding():
    found = 0
    for seed in range(300):
        h = analysis_fast(table(rng(seed), sd=0.04))
        found += any(h[k]["outcome"] in (POSITIVE, NEGATIVE) for k in ("H1", "HR", "H2", "H5"))
    assert found / 300 < 0.05 + 3 * np.sqrt(0.05 * 0.95 / 300)


def analysis_fast(t):
    """The analysis without the slow randomisation tests."""
    real, analysis.stats.sign_flip_p = analysis.stats.sign_flip_p, lambda *a, **k: None
    try:
        return analysis.analyse(t)["hypotheses"]
    finally:
        analysis.stats.sign_flip_p = real


def test_planted_effects_are_found():
    """Mean 0.06, SD 0.04, 40 seeds (decision log): every hypothesis with an effect must reject."""
    t = table(rng(1), stale=0.06, groups={"wd": 0.06, "add": 0.0}, per=0.0, mcsc={"add": 0.06}, per_mcsc=-0.12)
    a = analysis.analyse(t)
    h = {k: r["outcome"] for k, r in a["hypotheses"].items()}
    assert h == {"H1": POSITIVE, "HR": POSITIVE, "H2": POSITIVE, "H3": "superior", "H5": NOT_SHOWN, "H2m": NEGATIVE, "H3m": "superior"}
    for k, true in (("H1", 0.06), ("HR", 0.06), ("H2", 0.06), ("H3", 0.06), ("H2m", -0.06), ("H3m", 0.12)):
        lo, hi = a["hypotheses"][k]["test_interval"]["ends"] if k != "H3" else a["hypotheses"][k]["ci95"]
        assert abs(a["hypotheses"][k]["mean"] - true) < 0.03 and lo - 0.01 < true < hi + 0.01
    assert a["pattern"] == "A" and a["attribution"]["leader"] == "wd" and a["attribution"]["dominance"]


def test_equivalence_is_found_when_it_is_true():
    a = analysis.analyse(table(rng(2), stale=0.06, groups={"wd": 0.03, "add": 0.03}, sd=0.03))
    r = a["hypotheses"]["H3"]
    assert r["outcome"] == "equivalent" and not r["seed_dependent"]["label"] and not r["small_difference"]
    assert r["unseen_share"] == pytest.approx(0.0722, abs=1e-3)


# ---------------------------------------------------------------- the four outcomes and the labels
def verdict(d, h="H3"):
    r = analysis._one(h, np.asarray(d, float), None)
    r["holm"] = {"level": 0.01, "rejected": r["p"] <= 0.01}
    analysis._classify_equivalence(h, np.asarray(d, float), r)
    return r


def spread(mean, sd, n=40):
    x = np.linspace(-1, 1, n)
    return mean + sd * x / x.std(ddof=1)


def test_four_outcomes_in_their_order():
    assert verdict(spread(0.0, 0.03))["outcome"] == "equivalent"
    small = verdict(spread(0.01, 0.005))
    assert small["outcome"] == "equivalent" and small["small_difference"]
    assert verdict(spread(0.05, 0.03))["outcome"] == "superior"
    assert verdict(spread(-0.05, 0.03))["outcome"] == "inferior"
    assert verdict(spread(0.02, 0.10))["outcome"] == "inconclusive"
    assert verdict(np.zeros(40))["outcome"] == "equivalent" and verdict(np.full(40, 0.04))["outcome"] == "superior"
    constant = verdict(np.full(40, 0.01))
    assert constant["outcome"] == "equivalent" and constant["small_difference"] and constant["status"] == "degenerate"


def test_seed_dependent_label():
    d = spread(0.0, 0.01, 119)
    r = verdict(np.r_[d, 0.3])
    assert r["outcome"] == "equivalent" and r["seed_dependent"] == {"label": True, "outliers": 1, "trimmed_test_fails": False}
    assert "seed-dependent (1 outlying" in claims.timing("H3", r) and "without one having been seen" not in claims.timing("H3", r)


def test_bound_on_unseen_seeds_stands_wherever_no_seed_is_an_outlier():
    r = verdict(spread(0.0, 0.03))
    r["seed_dependent"] = {"label": True, "outliers": 0, "trimmed_test_fails": True}
    text = claims.timing("H3", r)
    assert "0 outlying seeds; the test on trimmed means does not reject" in text and "Up to 7.2% of all seeds" in text


def test_seeds_that_are_nearly_all_zero():
    """The middle seeds are all 0: the trimmed mean has no spread, and every number must stay a number."""
    d = np.zeros(40)
    d[:5] = 0.05
    t = {a: {k: v.copy() for k, v in table(rng(1))["F"].items()} for a in ARMS}
    t["M-drift"]["mcc post"] = t["F"]["mcc post"] + d
    t["M-drift"]["mcsc post"] = t["F"]["mcsc post"] + d
    a = analysis.analyse(t)
    assert a["hypotheses"]["HR"]["trimmed"]["p"] == 1 and a["hypotheses"]["H3"]["trimmed"]["p"] == 0
    from rulelayer.store import without_nan

    assert without_nan(a)[1] == [] and without_nan({"a": [1.0, float("nan")]}) == ({"a": [1.0, None]}, ["/a/1"])


# ---------------------------------------------------------------- what cannot be evaluated
def test_rules_that_never_act():
    t = table(rng(3), stale=0.06, groups={"wd": 0.06})
    t["F"]["coverage pre"][:21] = 0.0
    a = analysis.analyse(t)
    assert {h for h, r in a["hypotheses"].items() if r["status"] == "not evaluable"} == {"H1", "H5"}
    assert a["hypotheses"]["H1"]["p"] == 1 and a["pattern"] is None and a["hypotheses"]["HR"]["outcome"] == POSITIVE
    assert a["hypotheses"]["H1"]["trimmed"]["p"] is None and a["hypotheses"]["H1"]["sign_flip_p"] is None  # estimates without a test
    assert "HR: positive, over a detector with almost no initial rules" in " ".join(claims.scenario("SC3", a))
    text = " ".join(claims.scenario("SC3", a))
    assert "almost no initial rules" in text and "No core pattern" in text and "no effective initial rule layer" in text
    t["F"]["coverage pre"][20] = 0.5  # exactly half is not more than half
    assert analysis.analyse(t)["blocked"] == {}


def test_signal_that_never_leads_to_maintenance():
    t = table(rng(3), stale=0.06)
    t["M-drift"]["maintained"][:] = 0
    a = analysis.analyse(t)
    assert set(a["blocked"]) == {"HR", "H2", "H2m", "H3", "H3m"} and a["pattern"] is None
    assert a["hypotheses"]["H1"]["outcome"] == POSITIVE
    assert a["hypotheses"]["H1"]["holm"]["level"] in (0.05 / 5, 0.05 / 4)  # the family keeps its size of five
    pooled = analysis.synthesise({s: a for s in POOLED})
    assert pooled["directions"]["HR"]["pooled"] is None and pooled["directions"]["HR"]["left_out"]["SC2"]["value"] is not None
    assert "H5 then describes rules that were not maintained" in " ".join(claims.scenario("SC2", a))
    # one such scenario: it is named, and the sentences list only the streams that were pooled
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.03) | {"SC5": a}
    p = analysis.programme(s)
    text = claims.headline(p["primary"], p["without the second dataset"], s)
    timing = next(x for x in text if x.startswith("Timing rule maintenance"))
    assert "APPRAISE" not in timing and "CSE-CIC-IDS2018: SC6, SC7" in timing
    for h in ("HR", "H2", "H2m", "H3", "H3m"):
        assert any(x.startswith(f"{h}: SC5 is left out (the drift signal did not lead to maintenance; its value is") for x in text)


def test_not_evaluable_comes_before_degenerate():
    t = table(rng(3))
    t["N"] = t["F"]
    t["F"]["coverage pre"][:] = 0
    r = analysis.analyse(t)["hypotheses"]["H1"]
    assert r["status"] == "not evaluable" and r["p"] == 1


def test_too_many_failures_void_the_tests():
    a = analysis.analyse(table(rng(4), n=35), planned=40)
    assert a["void"] and a["pattern"] is None and all(r["outcome"] is None for r in a["hypotheses"].values())
    assert not analysis.analyse(table(rng(4), n=36), planned=40)["void"]
    assert "described only" in " ".join(claims.scenario("SC2", a))


# ---------------------------------------------------------------- synthesis and claim rules
def world(effects, **more):
    """Scenario results for a true recovery `effects[s]` that comes from withdrawal."""
    return {s: analysis.analyse(table(rng(i + 10), stale=e + 0.02, groups={"wd": e}, **more)) for i, (s, e) in enumerate(effects.items())}


def test_consistent_direction_and_its_wider_claims():
    s = world(dict.fromkeys(POOLED, 0.06))
    p = analysis.programme(s)
    d = p["primary"]["directions"]["HR"]
    assert d["meets"] == POSITIVE and d["wider"] == {"second dataset": True, "natural": True, "same sign only": []}
    assert p["primary"]["pattern"] in "AB" and p["primary"]["dominance"]["dominance"] and p["primary"]["dominance"]["leader"] == "wd"
    text = claims.headline(p["primary"], p["without the second dataset"], s)
    assert any("on average across the pooled streams (CIC-IDS2017: SC2, SC3, SC4; APPRAISE: SC5; CSE-CIC-IDS2018: SC6, SC7)" in x for x in text)
    assert any("in natural traffic from APPRAISE" in x for x in text)


def test_one_opposite_scenario_is_tolerated_two_are_not():
    r = lambda m, half=0.01: {"mean": m, "se": half / 2, "ci95": [m - half, m + half]}
    five = {f"S{i}": r(0.05) for i in range(5)}
    assert analysis.consistent_direction(five)["meets"] == POSITIVE
    assert analysis.consistent_direction(five | {"S5": r(-0.005)})["conditions"] == [True, True, True]
    assert analysis.consistent_direction(five | {"S5": r(-0.02)})["conditions"][2] is False  # significantly opposite
    assert analysis.consistent_direction(five | {"S5": r(-0.001), "S6": r(-0.001)})["conditions"][1] is False
    three = {"a": r(0.05), "b": r(0.05), "c": r(-0.001)}
    assert analysis.consistent_direction(three)["conditions"][1] is False  # with three, all must agree
    assert analysis.consistent_direction({"a": r(0.05), "b": r(0.05)})["pooled"] is None


def test_scenarios_that_disagree_have_no_headline():
    s = world(dict(zip(POOLED, (0.08, -0.08, 0.08, -0.08, 0.08, -0.08))))
    p = analysis.programme(s)
    assert p["primary"]["pattern"] is None
    text = " ".join(claims.headline(p["primary"], p["without the second dataset"], s))
    assert "Heterogeneous or inconclusive" in text and "not evidence of no effect" in text and "Pattern A," not in text


def test_group_without_effect_does_not_block_dominance():
    """Shapley credit of exactly 0 in every seed of one scenario leaves out that scenario for that group only."""
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    assert analysis.synthesise(s)["dominance"]["dominance"]
    zero = {"n": 40, "missing": 0, "mean": 0.0, "sd": 0.0, "se": 0.0, "ci95": [0.0, 0.0]}
    s["SC5"]["attribution"]["shapley"]["re"] = zero
    got = analysis.synthesise(s)["dominance"]
    assert got["dominance"] and got["most"] and got["shapley"]["re"]["constant"] == {"SC5": 0.0}
    for x in s.values():
        x["attribution"]["shapley"]["re"] = zero
    got = analysis.synthesise(s)["dominance"]
    assert got["dominance"] and got["shapley"]["re"] is None


def test_conditions_of_dominance_must_hold_in_the_same_scenarios():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    s["SC2"]["attribution"]["wd_minus_add_alone"]["mean"] = -0.001
    assert analysis.synthesise(s)["dominance"]["does_not_fit"] == ["SC2"] and analysis.synthesise(s)["dominance"]["dominance"]
    s["SC3"]["attribution"]["shapley"]["cr"]["mean"] = 0.5  # fails the other condition, in another scenario
    assert not analysis.synthesise(s)["dominance"]["dominance"]


def test_synthesis_never_says_not_shown():
    s = world(dict(zip(POOLED, (0.08, -0.08, 0.08, -0.08, 0.08, -0.08))))
    p = analysis.programme(s)
    text = " ".join(claims.headline(p["primary"], p["without the second dataset"], s))
    assert "was shown" not in text and "withdrawal against addition is heterogeneous or inconclusive" in text
    assert "SC2 to SC5 alone: pattern" in text


def test_h5_stands_beside_patterns_c_and_e():
    s = {k: analysis.analyse(table(rng(i + 30), stale=0.05, groups={"wd": -0.05}, sd=0.02)) for i, k in enumerate(POOLED)}
    p = analysis.programme(s)
    assert p["primary"]["pattern"] == "E" and p["primary"]["directions"]["H5"]["meets"] == NEGATIVE
    text = " ".join(claims.headline(p["primary"], p["without the second dataset"], s))
    assert "The maintained hybrid was worse than the detector alone" in text


def test_equivalence_across_scenarios():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.03)
    e = analysis.synthesise(s)["equivalence"]["H3"]
    assert e["meets"] and e["wider"] == {"second dataset": True, "natural": True} and e["trivial"] == []
    flat = {k: analysis.analyse(table(rng(i), sd=0.03)) for i, k in enumerate(POOLED)}  # maintenance gains nothing
    e = analysis.synthesise(flat)["equivalence"]["H3"]
    assert e["meets"] and not e["wider"]["second dataset"] and len(e["trivial"]) >= 5
    one_off = dict(s, SC4=analysis.analyse(table(rng(5), sd=0.03, groups={"wd": 0.06}, per=0.0)))
    assert not analysis.synthesise(one_off)["equivalence"]["H3"]["meets"]


def test_sensitivity_syntheses():
    p = analysis.programme(world(dict.fromkeys(("SC1",) + POOLED, 0.06)))
    assert set(p) == {"primary", "without the second dataset", "with SC1"} | {f"without {s}" for s in POOLED}
    assert len(p["with SC1"]["directions"]["H1"]["scenarios"]) == 7 and "SC1" not in p["primary"]["scenarios"]


# ---------------------------------------------------------------- the claim map
@pytest.mark.parametrize("h1,hr,h5,letter,words", [
    (POSITIVE, POSITIVE, POSITIVE, "A", "also detects better than the detector alone"),
    (POSITIVE, POSITIVE, NOT_SHOWN, "A", "No detection loss against the detector alone was shown"),
    (POSITIVE, POSITIVE, NEGATIVE, "B", "does not remove it"),
    (NOT_SHOWN, POSITIVE, NOT_SHOWN, "C", "nevertheless improved"),
    (NOT_SHOWN, NOT_SHOWN, NOT_SHOWN, "C", "no measurable difference"),
    (NEGATIVE, NEGATIVE, NEGATIVE, "C", "rule authority cost less after the shift than before it. Maintenance made detection worse"),
    (POSITIVE, NOT_SHOWN, NEGATIVE, "D", "did not measurably improve on frozen rules"),
    (POSITIVE, NEGATIVE, NEGATIVE, "E", "made detection worse"),
])  # fmt: skip
def test_every_core_pattern(h1, hr, h5, letter, words):
    r = {"H1": {"outcome": h1}, "HR": {"outcome": hr}, "H5": {"outcome": h5}}
    assert analysis.pattern(r) == letter
    text = claims.core(letter, h1, hr, h5, "+0.001, 95% interval [-0.010, +0.012]")
    assert words in text and (h5 != NOT_SHOWN or letter != "A" or "[-0.010" in text)


def test_dominance_needs_all_four_conditions():
    leads = lambda **k: analysis.analyse(table(rng(6), stale=0.10, sd=0.02, **k))["attribution"]
    good = leads(groups={"wd": 0.08, "add": 0.01})
    assert good["dominance"] and good["most"] and "Most of the improvement over frozen rules" in claims.attribution(good)
    third = leads(groups={"wd": 0.05, "add": 0.0, "cr": 0.08})  # another group has more credit
    assert third["leader"] == "wd" and not third["dominance"] and not third["conditions"]["largest"]
    assert claims.attribution(third) == "Withdrawal receives more Shapley credit than addition, but not robustly."
    harm = leads(groups={"wd": -0.02, "add": -0.08})
    assert harm["leader"] == "wd" and not harm["conditions"]["recovery"] and not harm["dominance"]
    other = leads(groups={"wd": 0.03, "add": 0.06})
    assert other["leader"] == "add" and other["dominance"] and "adding and refining" in claims.attribution(other)


def test_forest_and_rebuild_sentences():
    r = lambda lo, hi: {"mean": (lo + hi) / 2, "ci95": [lo, hi]}
    assert "better than" in claims.forest("N", r(0.01, 0.03)) and "worse than" in claims.forest("M-drift", r(-0.03, -0.01))
    assert "no difference was established" in claims.forest("N", r(-0.01, 0.01))
    c = lambda m: {"pooled": {"ci95": [0.01, 0.02]}, "meets": m}
    assert "better than rebuilding" in claims.rebuild(c(POSITIVE), {}) and "not recommended" not in claims.rebuild(c(POSITIVE), {})
    assert "Rebuilding the whole" in claims.rebuild(c(NEGATIVE), {}) and "not recommended" in claims.rebuild(c(NEGATIVE), {"churn": "x"})
    assert "did not distinguish" in claims.rebuild({"pooled": None, "meets": None}, {})
    assert "but not without them" in claims.rebuild(c(POSITIVE), {}, {"meets": None})
    assert "but not without them" not in claims.rebuild(c(POSITIVE), {}, {"meets": POSITIVE})


def test_corrected_data_stand_beside_the_same_seeds():
    t, other = table(rng(7), n=10, groups={"wd": 0.10}, stale=0.12), table(rng(8), n=10, groups={"wd": -0.10}, stale=0.12)
    four = lambda x: {a: x[a] for a in ("N", "F", "M-drift", "M-per")}
    r = analysis.corrected(four(other), four(t))
    assert r["HR"]["sign_differs"] and not r["H1"]["sign_differs"] and r["HR"]["original"]["mean"] > 0.05
    text = claims.corrected(r)
    assert text[1].endswith("The sign differs.") and "the same 10 seeds on the original data" in text[0]


def test_values_of_every_seed_are_kept():
    t = table(rng(9))
    r = analysis.by_seed(t, range(40))
    assert r["estimands"]["HR"][3] == pytest.approx(t["M-drift"]["mcc post"][3] - t["F"]["mcc post"][3]) and len(r["arms"]) == len(ARMS)


# ---------------------------------------------------------------- secondary estimates
def test_missing_values_are_left_out_and_counted():
    r = analysis.estimate([1.0, np.nan, 3.0])
    assert r["n"] == 2 and r["missing"] == 1 and r["mean"] == 2
    assert analysis.estimate([np.nan])["mean"] is None


def test_secondary_and_factor_estimates():
    t = table(rng(7), groups={"wd": 0.05}, stale=0.05)
    s = analysis.secondary(t)
    assert s["M-drift - F"]["mcc"]["mean"] == pytest.approx(np.mean(t["M-drift"]["mcc post"] - t["F"]["mcc post"]))
    assert s["H3 and H3m where both completed equally many"]["H3"]["n"] == 40
    assert s["the estimands on PR-AUC"]["HR"]["mean"] == pytest.approx(np.mean(t["M-drift"]["ap post"] - t["F"]["ap post"]))
    phi = s["Shapley values, mcc post"]
    assert sum(v["mean"] for v in phi.values()) == pytest.approx(s["M-drift - F"]["mcc"]["mean"])
    f = analysis.factor({a: t[a] for a in ("N", "F", "M-drift", "M-per")}, t)
    assert f["mcc"]["M-drift, level minus reference"]["mean"] == 0 and f["H1"]["level minus reference"]["mean"] == 0


# ---------------------------------------------------------------- seeds and early check
def test_seed_rule():
    assert blinded.seeds_needed(spread(0, 0.03)) == {"n_final": 40, "underpowered": False}
    assert blinded.seeds_needed(spread(0, 0.06))["n_final"] == 60
    assert blinded.seeds_needed(spread(0, 0.2)) == {"n_final": 120, "underpowered": True}
    assert blinded.seeds_needed(spread(0, 0.08), n_max=80) == {"n_final": 80, "underpowered": True}
    assert blinded.seeds_needed(spread(0.05, 0.03))["n_final"] > 40  # a mean difference counts as spread
    for s in (0.03, 0.05, 0.055, 0.07, 0.085, 0.0899):  # the smallest multiple of 10 with power 0.80
        from rulelayer.stats import tost_power

        d = spread(0, s)
        n, sb = blinded.seeds_needed(d)["n_final"], blinded.blinded_sd(d)
        assert tost_power(n, sb, 0.03, 0.01) >= 0.8 and (n == 40 or tost_power(n - 10, sb, 0.03, 0.01) < 0.8)


def test_early_verdict():
    some, none = np.full(40, 0.8), np.zeros(40)
    quiet, loud = spread(0.0, 0.03), spread(0.05, 0.03)
    say = lambda a, b: blinded.early_verdict({"EC1": a, "EC2": b})
    assert say((quiet, some), (quiet, some)) == "no-go"
    assert say((quiet, some), (loud, some)) == say((-loud, some), (quiet, some)) == "go"  # the direction plays no part
    assert say((loud, none), (quiet, some)) == "no-go"  # rules that never act show nothing
    assert say((spread(0, 0.2), some), (quiet, some)) == "go"  # too uncertain to rule an effect out
    assert say((quiet[:35], some[:35]), (quiet, some)) == "no verdict"
    assert say((np.zeros(40), some), (np.zeros(40), some)) == "no-go"


def test_simulated_error_rates_repeat_those_of_the_protocol():
    """Protocol 8.5 and 10.1, to three combined standard errors plus the rounding of the text."""
    from rulelayer.simulations import early_check, seed_rule

    def close(got, runs, stated, digits, stated_runs):
        slack = 3 * np.sqrt(stated * (1 - stated) * (1 / runs + 1 / stated_runs)) + 0.5 * 10**-digits
        assert abs(got - stated) <= slack, (got, stated, slack)

    n = 8_000
    for sd, error, power in ((0.04, 0.011, 0.98), (0.06, 0.013, 0.88), (0.10, 0.010, 0.64)):
        close(seed_rule(0.03, sd, runs=n)["equivalent"], n, error, 3, 12_000)
        close(seed_rule(0.0, sd, runs=n)["equivalent"], n, power, 2, 12_000)
    for sd, stated in ((0.04, 0.98), (0.05, 0.84), (0.06, 0.55)):
        close(early_check(0.0, sd, runs=n)["no_go"], n, stated, 2, 40_000)
    close(early_check(0.03, 0.01, 0.05, runs=n)["no_go"], n, 0.02, 2, 40_000)
