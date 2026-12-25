"""The analysis on made-up tables of seed results (protocol 8, 9)."""
from copy import deepcopy

import numpy as np
import pytest

from rulelayer import analysis, blinded, claims
from rulelayer.analysis import NEGATIVE, NOT_SHOWN, POSITIVE, POOLED
from rulelayer.outcomes import DETECTION, EXPLANATION
from rulelayer.settings import COALITIONS, CORE_ARMS, FURTHER, GROUPS, coalition_name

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
    assert "seed-dependent (1 outlying" in " ".join(claims.timing("H3", r)) and "without one having been seen" not in " ".join(claims.timing("H3", r))


def test_bound_on_unseen_seeds_stands_wherever_no_seed_is_an_outlier():
    r = verdict(spread(0.0, 0.03))
    r["seed_dependent"] = {"label": True, "outliers": 0, "trimmed_test_fails": True}
    text = " ".join(claims.timing("H3", r))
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
def tables_of(name, first=1_000, **effects):
    return [table(rng(first + 10 * int(name[2]) + k), n=5, **effects) for k in range(len(FURTHER[name]))]


def repeated(name, first=1_000, streams=8, **effects):
    """Results of the further streams of a scenario: the same true effects, other draws."""
    return analysis.further({x: t if k < streams else None for k, (x, t) in enumerate(zip(FURTHER[name], tables_of(name, first, **effects)))})


def studied(name, i, **effects):
    """One scenario with all its tests, and with further streams where the design has them."""
    a = analysis.analyse(table(rng(i), **effects))
    return a | {"further": repeated(name, **effects)} if name in FURTHER else a


def world(effects, **more):
    """Scenario results for a true recovery `effects[s]` that comes from withdrawal."""
    return {s: studied(s, i + 10, stale=e + 0.02, groups={"wd": e}, **more) for i, (s, e) in enumerate(effects.items())}


def test_consistent_direction_and_its_wider_claims():
    s = world(dict.fromkeys(POOLED, 0.06))
    p = analysis.programme(s)
    d = p["primary"]["directions"]["HR"]
    assert d["meets"] == POSITIVE and d["wider"] == {"second dataset": True, "natural": True, "not confirmed": [], "reversed": [], "same sign only": []}
    assert p["primary"]["pattern"] in "AB" and p["primary"]["dominance"]["dominance"] and p["primary"]["dominance"]["leader"] == "wd"
    assert "plain means" not in claims.attribution(p["primary"]["dominance"]) or p["primary"]["dominance"]["plain_means"]
    text = claims.headline(p["primary"], p["without the second dataset"], s)
    assert any("on average across the pooled streams (CIC-IDS2017: SC2, SC3, SC4; APPRAISE: SC5; CSE-CIC-IDS2018: SC6, SC7)" in x for x in text)
    assert any("in the natural traffic of APPRAISE, there confirmed on other samples of the same weeks" in x for x in text)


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
    # two neighbouring sentences may give a plain mean and a pooled value of one group: both must say which
    assert "(plain means over the same scenarios" in claims.attribution(got) and "pooled by the synthesis model" in claims.four_shares(got)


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
    assert "The maintained hybrid was worse than the detector alone" in text and claims.DIVIDES in text


def test_equivalence_across_scenarios():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.03)
    e = analysis.synthesise(s)["equivalence"]["H3"]
    assert e["meets"] and e["wider"] == {"second dataset": True, "natural": True, "not confirmed": []} and e["trivial"] == []
    flat = {k: analysis.analyse(table(rng(i), sd=0.03)) for i, k in enumerate(POOLED)}  # maintenance gains nothing
    e = analysis.synthesise(flat)["equivalence"]["H3"]
    assert e["meets"] and not e["wider"]["second dataset"] and len(e["trivial"]) >= 5
    one_off = dict(s, SC4=analysis.analyse(table(rng(5), sd=0.03, groups={"wd": 0.06}, per=0.0)))
    assert not analysis.synthesise(one_off)["equivalence"]["H3"]["meets"]


def test_sensitivity_syntheses():
    p = analysis.programme(world(dict.fromkeys(("SC1",) + POOLED, 0.06)))
    assert set(p) == {"primary", "without the second dataset", "with SC1"} | {f"without {s}" for s in POOLED}
    assert len(p["with SC1"]["directions"]["H1"]["scenarios"]) == 7 and "SC1" not in p["primary"]["scenarios"]


# ---------------------------------------------------------------- ties and rounding noise
def twins(seed, one="wd", two="cr"):
    """Either of two groups alone brings the whole gain, as if they did the same thing."""
    t, r = table(rng(seed), stale=0.10, sd=0.02), rng(seed + 1000)
    base, gain = t["F"]["mcc post"].copy(), r.normal(0.05, 0.02, 40)
    for c in COALITIONS:
        t[coalition_name(c)]["mcc post"] = base + (gain if {one, two} & c else 0)
    return t


def test_a_tie_is_not_the_largest_share():
    s = {k: analysis.analyse(twins(i)) for i, k in enumerate(POOLED)}
    a = s["SC2"]["attribution"]
    assert a["leader"] == "wd" and a["shapley"]["wd"]["mean"] == a["shapley"]["cr"]["mean"]
    assert not a["conditions"]["largest"] and not a["dominance"] and not a["most"] and "but not robustly" in claims.attribution(a)
    dom = analysis.synthesise(s)["dominance"]
    assert dom["leader"] == "wd" and not dom["conditions"]["largest"] and not dom["dominance"]


def test_a_hair_s_breadth_is_said_beside_the_largest_share():
    """The rule of 8.1 asks for the largest value only. Withdrawal leads refresh by 0.000005 here."""
    t = twins(9)
    for c in COALITIONS:
        if "wd" in c:
            t[coalition_name(c)]["mcc post"] = t[coalition_name(c)]["mcc post"] + 5e-6
    a = analysis.analyse(t)["attribution"]
    text = claims.attribution(a)
    assert a["dominance"] and "the next is confidence refresh with +0.02" in text and "a difference of +5e-06." in text
    assert claims.four_shares(a).count("95% interval") == 2 and "reactivation 0 in every seed" in claims.four_shares(a)


def test_rounding_noise_is_neither_an_effect_nor_variation():
    t, r = twins(5, "wd", "add"), rng(6)
    for c in COALITIONS:
        t[coalition_name(c)]["mcc post"] = t[coalition_name(c)]["mcc post"] + r.choice([-1e-16, 0, 1e-16, 2e-16], 40)
    a = analysis.analyse(t)
    assert a["hypotheses"]["H2"]["status"] == "degenerate" and a["hypotheses"]["H2"]["outcome"] == NOT_SHOWN and a["attribution"]["leader"] is None
    assert analysis.estimate(np.full(7, 0.1) + r.choice([0, 1e-17], 7))["se"] == 0


def test_groups_are_compared_over_the_same_scenarios():
    """Refresh does nothing in three scenarios. Pooled over the other three it would seem the largest."""
    s = world(dict.fromkeys(POOLED, 0.03), sd=0.01)
    zero = {"n": 40, "missing": 0, "mean": 0.0, "sd": 0.0, "se": 0.0, "ci95": [0.0, 0.0]}
    for k in POOLED:
        s[k]["attribution"]["shapley"]["cr"] = zero if k in POOLED[:3] else zero | {"mean": 0.035, "sd": 0.01, "se": 0.0016}
    dom = analysis.synthesise(s)["dominance"]
    assert dom["compared"]["cr"] == pytest.approx(0.0175) and dom["conditions"]["largest"]
    assert dom["does_not_fit"] == list(POOLED[3:]) and not dom["dominance"]


# ---------------------------------------------------------------- sentences no stronger than the rule behind them
def headline(s):
    p = analysis.programme(s)
    return p["primary"], p["without the second dataset"], claims.headline(p["primary"], p["without the second dataset"], s)


def test_h5_without_maintenance_is_named_and_does_not_reach_natural_traffic():
    effects = {"stale": 0.06, "groups": {"wd": -0.02}, "sd": 0.02}
    s = {k: studied(k, i + 50, **effects) for i, k in enumerate(POOLED)}
    assert headline(s)[0]["directions"]["H5"]["wider"]["natural"]
    idle = table(rng(60), **effects)
    idle["M-drift"]["maintained"][:] = 0
    primary, _, text = headline(s | {"SC5": analysis.analyse(idle) | {"further": s["SC5"]["further"]}})
    h5 = primary["directions"]["H5"]
    assert h5["meets"] == NEGATIVE and "SC5" in h5["scenarios"] and h5["unmaintained"] == ["SC5"]
    assert not h5["wider"]["natural"] and h5["wider"]["second dataset"] and h5["wider"]["same sign only"] == []
    said = next(x for x in text if "The maintained hybrid was worse" in x)
    assert "natural traffic" not in said and any(x.startswith("In SC5, in more than half of the seeds, the drift signal led to no maintenance after the change.") for x in text)


def test_claims_that_rest_on_different_streams_list_them_apart():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    idle = table(rng(61), stale=0.08, sd=0.02)
    idle["M-drift"]["maintained"][:] = 0
    text = headline(s | {"SC5": analysis.analyse(idle)})[2]
    said = next(x for x in text if x.startswith("Pattern "))
    assert "for H1" in said and "APPRAISE: SC5; CSE-CIC-IDS2018: SC6, SC7 | for HR, CIC-IDS2017: SC2, SC3, SC4; CSE-CIC-IDS2018: SC6, SC7)" in said
    assert claims.streams({"H1": ["SC2"], "HR": ["SC2"]}) == "on average across the pooled streams (CIC-IDS2017: SC2)"


def test_only_pooled_scenarios_are_said_to_lack_rules():
    s, bare = world(dict.fromkeys(POOLED, 0.06), sd=0.02), table(rng(62), n=30, stale=0.08, sd=0.02)
    bare["F"]["coverage pre"][:] = 0
    s["SC4"] = analysis.analyse(bare, planned=40)  # void as well
    assert s["SC4"]["void"] and not any("In SC4, the comparison with frozen rules" in x for x in headline(s)[2])


def test_most_reaches_only_scenarios_that_support_most():
    s = world(dict.fromkeys(POOLED, 0.08), sd=0.01)
    primary, _, text = headline(s)
    assert primary["dominance"]["most"] and any(x.startswith("Most of") and "natural traffic" in x for x in text)
    s["SC5"] = studied("SC5", 70, sd=0.01, stale=0.10, groups={"wd": 0.035, "add": 0.015, "re": 0.015, "cr": 0.015})
    primary, _, text = headline(s)
    assert s["SC5"]["attribution"]["dominance"] and not s["SC5"]["attribution"]["most"]
    assert primary["dominance"]["most"] and primary["dominance"]["wider"] == {"second dataset": True, "natural": False}
    assert "natural traffic" not in next(x for x in text if x.startswith("Most of"))


def test_scope_names_the_first_dataset_only_if_its_streams_meet_the_rule():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    primary, before, _ = headline(s)
    both = claims.scope(["HR"], primary, before)
    assert "also on constructed streams from CIC-IDS2017, and from CSE-CIC-IDS2018, there confirmed on further streams;" in both and "; each scenario on CIC-IDS2017 is one stream" in both and claims.ONLY_WITH not in both
    before["directions"]["HR"]["meets"] = None
    one = claims.scope(["HR"], primary, before)
    assert "also on constructed streams from CSE-CIC-IDS2018, there confirmed on further streams;" in one and one.endswith(claims.ONLY_WITH)


def test_only_with_the_second_dataset_is_said_only_when_true():
    primary, before, _ = headline(world(dict.fromkeys(POOLED, 0.06), sd=0.02))
    says = lambda a, b: claims.ONLY_WITH in claims.scope(["HR", "H2", "dominance"], a, b)
    assert primary["dominance"]["most"] and before["dominance"]["most"] and not says(primary, before)
    weaker = lambda x, **k: deepcopy(x) | {"dominance": x["dominance"] | k}
    assert not says(weaker(primary, most=False), before)  # SC2 to SC5 meet even more than what is said
    assert says(primary, weaker(before, most=False)) and says(primary, weaker(before, dominance=False, most=False))
    assert says(primary, weaker(before, leader="add"))


def test_both_measures_of_timing_stand_in_one_sentence_when_they_differ():
    differ = headline({k: studied(k, i + 80, stale=0.08, groups={"wd": 0.06}, per_mcsc=0.09, sd=0.02) for i, k in enumerate(POOLED)})
    assert differ[0]["equivalence"]["H3"]["meets"] and not differ[0]["equivalence"]["H3m"]["meets"]
    said = [x for x in differ[2] if "0.03 MCC over a fixed schedule" in x]
    assert len(said) == 1 and "; but in the other measure: whether signal-timed" in said[0]
    one = " ".join(claims.scenario("SC2", analysis.analyse(table(rng(80), stale=0.08, groups={"wd": 0.06}, per_mcsc=-0.09, sd=0.02))))
    assert "literature; but in the other measure: maintenance timed with detector updates by the supervised signal outperformed" in one
    assert "coverage. For H3: Up to 7.2% of all seeds" in one  # the bound belongs to H3 and follows the sentence
    same = headline(world(dict.fromkeys(POOLED, 0.06), sd=0.02))[2]
    assert not any("in the other measure" in x for x in same) and sum(x.startswith("Timing rule maintenance") for x in same) == 2


def test_every_pooled_value_is_given_and_what_meets_its_rule_is_said():
    """H1 differs between the scenarios, so there is no headline; HR and H5 are negative everywhere."""
    s = {k: studied(k, i + 90, stale=0.05 * (-1) ** i, groups={"wd": -0.10}, sd=0.02) for i, k in enumerate(POOLED)}
    primary, _, text = headline(s)
    assert primary["pattern"] is None and primary["directions"]["HR"]["meets"] == primary["directions"]["H5"]["meets"] == NEGATIVE
    assert any(x.startswith("HR by itself: negative (-0.1") for x in text) and any("worse than the detector alone" in x for x in text)
    values = next(x for x in text if x.startswith("All pooled scenarios: pattern none"))
    assert all(f"{h} m" in values for h in ("H1", "HR", "H2", "H5", "H2m", "H3", "H3m")) and values.count(", 95% interval") == 7
    assert values.count("90% interval [") == 2 and values.count("[between scenarios: tau") == values.count("95% prediction interval") == 7
    assert "0.81" in next(x for x in text if x.startswith("Wider wording rests on"))


def test_fewer_than_three_scenarios_are_no_synthesis():
    s = world(dict.fromkeys(("SC2", "SC6"), 0.06))
    text = " ".join(headline(s)[2])
    assert "H1 has no synthesis: fewer than three evaluable scenarios" in text and "misses its rule (" not in text
    assert text.count("has no synthesis: fewer than three evaluable scenarios.") >= 2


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
    assert "the next is " in claims.attribution(good) and "a difference of +0.0" in claims.attribution(good)
    third = leads(groups={"wd": 0.05, "add": 0.0, "cr": 0.08})  # another group has more credit
    assert third["leader"] == "wd" and not third["dominance"] and not third["conditions"]["largest"]
    assert claims.attribution(third) == "Withdrawal receives more Shapley credit than addition, but not robustly."
    harm = leads(groups={"wd": -0.02, "add": -0.08})
    assert harm["leader"] == "wd" and not harm["conditions"]["recovery"] and not harm["dominance"]
    other = leads(groups={"wd": 0.03, "add": 0.06})
    assert other["leader"] == "add" and other["dominance"] and "adding and refining" in claims.attribution(other)
    assert "the evidence is mixed." in claims.attribution(other) and "prior ablations" not in claims.attribution(good)


def test_forest_and_rebuild_sentences():
    r = lambda lo, hi: {"mean": (lo + hi) / 2, "ci95": [lo, hi], "n": 10}
    assert "better than" in claims.forest("N", r(0.01, 0.03)) and "worse than" in claims.forest("M-drift", r(-0.03, -0.01))
    assert "no difference was established" in claims.forest("N", r(-0.01, 0.01))
    c = lambda m: {"pooled": {"mean": 0.015, "ci95": [0.01, 0.02]}, "meets": m, "scenarios": ["SC2", "SC5", "SC6"]}
    assert "on average across the pooled streams (CIC-IDS2017: SC2; APPRAISE: SC5; CSE-CIC-IDS2018: SC6)" in claims.rebuild(c(POSITIVE), {})
    assert "better than rebuilding" in claims.rebuild(c(POSITIVE), {}) and "not recommended" not in claims.rebuild(c(POSITIVE), {})
    assert "Rebuilding the whole" in claims.rebuild(c(NEGATIVE), {}) and "not recommended" in claims.rebuild(c(NEGATIVE), {"churn": "x"})
    assert "did not distinguish" in claims.rebuild({"pooled": None, "meets": None}, {})
    before = lambda m: {"meets": m, "pooled": {"mean": 0.02, "ci95": [-0.01, 0.05]}}
    assert "but not without them" in claims.rebuild(c(POSITIVE), {}, before(None))
    assert "but not without them" not in claims.rebuild(c(POSITIVE), {}, before(POSITIVE))
    # SC2 to SC5 always stand beside the synthesis, also when only they meet the rule (8.4)
    assert "SC2 to SC5 alone meet the rule in favour of rebuilding (+0.020" in claims.rebuild(c(None), {}, before(NEGATIVE))
    assert "10 seeds, an estimate without a test" in claims.forest("N", r(-0.01, 0.01))


def test_corrected_data_stand_beside_the_same_seeds():
    t, other = table(rng(7), n=10, groups={"wd": 0.10}, stale=0.12), table(rng(8), n=10, groups={"wd": -0.10}, stale=0.12)
    r = analysis.beside_original(other, t)
    assert set(r) == {"H1", "HR", "H2", "H3", "H5", "H2m", "H3m"}
    assert r["HR"]["sign_differs"] and not r["H1"]["sign_differs"] and r["HR"]["original"]["mean"] > 0.05
    there, here = analysis.analyse(other), analysis.analyse(t)
    text = claims.corrected(r, there, here, here)
    assert text[1].endswith("The sign differs.") and "the same 10 seeds on the original data" in text[0]
    assert "pattern E (original, 10 seeds: A)" in text[-1] and "HR negative (original: positive)" in text[-1]
    assert claims.corrected(r, here, here)[-1].endswith("Every hypothesis has the same outcome as on the original data with as many seeds.")
    # a difference that comes from the number of seeds is not laid at the door of the labels (11.5)
    weak = {"stale": 0.014, "groups": {"wd": 0.014}, "sd": 0.04}
    long = analysis.analyse(table(rng(3), n=120, **weak))
    first = analysis.analyse({a: {k: v[:40] for k, v in c.items()} for a, c in table(rng(3), n=120, **weak).items()})
    assert long["hypotheses"]["HR"]["outcome"] == POSITIVE and first["hypotheses"]["HR"]["outcome"] == NOT_SHOWN
    text = claims.corrected(r, first, first, long)
    assert "the same outcome as on the original data with as many seeds" in text[-2]
    assert "With all 120 seeds" in text[-1] and "HR positive (first 40: not shown)" in text[-1] and "not of the labels" in text[-1]
    # failed runs of the scenario are not called a matter of the number of seeds (8.6)
    lost = analysis.analyse(table(rng(3), n=100, **weak), planned=120)
    text = " ".join(claims.corrected(r, first, first, lost))
    assert lost["void"] and "With all its seeds the scenario itself is void" in text and "its first 40 seeds" in text and "matter of the number" not in text
    # a void version is named, and the outcomes of the other are given (8.6)
    void = analysis.analyse(t, planned=40)
    text = claims.corrected(r, void, here)[-1]
    assert void["void"] and "failed on the corrected data." in text and "On the original data: H1 positive" in text and "On the corrected data" not in text
    assert claims.corrected({}, None, here)[-1] == "The corrected data have no usable run."
    same = deepcopy(t)
    same["M-drift"]["mcc post"][9] = np.nan  # the arm failed once on the corrected data: that seed leaves both sides
    r = analysis.beside_original(same, t)["HR"]
    assert r["version"]["mean"] == r["original"]["mean"] and r["version"]["n"] == r["original"]["n"] == 9 and not r["sign_differs"]


def test_the_synthesis_is_repeated_with_the_corrected_data():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    primary = analysis.synthesise(s)
    same = claims.with_corrected(primary, analysis.synthesise(s), ["SC2"])
    assert len(same) == 1 and same[0].endswith("Every claim rule that could be applied gives the same answer.")
    other = {x: studied(x, 40 + i, stale=0.02, groups={"wd": -0.06}, sd=0.02) for i, x in enumerate(("SC2", "SC3", "SC4"))}
    text = claims.with_corrected(primary, analysis.synthesise(s | other), list(other))[0]
    assert "SC2, SC3, SC4 on the corrected data: pattern none" in text and "HR misses its rule, instead of: meets its rule (positive)" in text
    # the same directions, but another group in front: the claim on attribution falls, and that is said
    other = {x: studied(x, 40 + i, stale=0.10, groups={"wd": 0.03, "re": 0.05}, sd=0.02) for i, x in enumerate(("SC2", "SC3", "SC4"))}
    again = analysis.synthesise(s | other)
    assert primary["dominance"]["most"] and not again["dominance"]["dominance"]
    text = claims.with_corrected(primary, again, list(other))[0]
    assert "The attribution allows no claim about the largest share (not met: enough scenarios agree), instead of: gives most of the improvement to withdrawal" in text
    # the reason is named: withdrawal has the largest share, but there is no recovery to divide
    other = {x: studied(x, 40 + i, stale=0.10, groups={"wd": 0.04, "add": -0.04}, sd=0.02) for i, x in enumerate(("SC2", "SC3", "SC4"))}
    again = analysis.synthesise(s | other)
    assert again["directions"]["HR"]["meets"] is None and again["directions"]["H2"]["meets"] == POSITIVE and again["dominance"]["conditions"]["largest"]
    text = claims.with_corrected(primary, again, list(other))[0]
    assert "The attribution allows no claim about the largest share (not met: HR is positive" in text and "the group has the largest share" not in text
    # a void version and one without any run are named
    void = analysis.analyse(table(rng(5), n=30, stale=0.08, groups={"wd": 0.06}, sd=0.02), 40)
    text = claims.with_corrected(primary, analysis.synthesise(s | {"SC3": void}), ["SC2", "SC3"], ["SC4"])
    assert any(x.startswith("Synthesis with the corrected data, HR: SC3 is left out") for x in text) and any("No usable run on the corrected data: SC4." in x for x in text)
    # no synthesis is no rule that was missed (8.4)
    four = {x: s[x] for x in ("SC2", "SC3", "SC4", "SC5")}
    text = claims.with_corrected(analysis.synthesise(four), analysis.synthesise(four | {"SC2": void, "SC3": void}), ["SC2", "SC3"])[0]
    assert "HR has no synthesis (fewer than three evaluable scenarios), instead of: meets its rule (positive)" in text and "misses its rule, instead of" not in text
    assert "The attribution has no synthesis" in text
    two = analysis.synthesise({x: s[x] for x in ("SC2", "SC3")})
    text = claims.with_corrected(two, two, ["SC2"])[0]
    assert "no claim rule could be applied" in text and "same answer" not in text


# ---------------------------------------------------------------- further streams, other attacks, the whole study
def test_the_unit_of_the_further_streams_is_the_stream():
    """Streams that differ among themselves: the interval must be the one over the means of the streams,
    not the much narrower one over all seeds."""
    from scipy import stats as sp

    shift = rng(5).normal(0, 0.05, 8)
    tables = {f"SC6-{k}": table(rng(100 + k), n=5, sd=0.01, stale=0.05, groups={"wd": 0.03 + shift[k]}) for k in range(8)}
    r = analysis.further(tables)["hypotheses"]["HR"]
    means = [float(np.mean(t["M-drift"]["mcc post"] - t["F"]["mcc post"])) for t in tables.values()]
    lo, hi = sp.t.interval(0.95, 7, np.mean(means), sp.sem(means))
    assert r["n"] == 8 and r["mean"] == pytest.approx(np.mean(means)) and r["ci95"] == pytest.approx([lo, hi])
    assert r["sd between streams"] == pytest.approx(np.std(means, ddof=1), rel=0.05) and r["sd between seeds"] == pytest.approx(0.01, rel=0.3)
    seeds = analysis.estimate(np.concatenate([t["M-drift"]["mcc post"] - t["F"]["mcc post"] for t in tables.values()]))
    assert hi - lo > 1.8 * (seeds["ci95"][1] - seeds["ci95"][0])
    alike = analysis.further({f"SC6-{k}": table(rng(200 + k), n=5, sd=0.02) for k in range(8)})["hypotheses"]["HR"]
    assert alike["sd between streams"] < 0.01  # what the seeds alone put into the means is taken out


def test_streams_with_few_seeds_do_not_look_different():
    """No spread between streams, four of them with one seed: the estimate, squared, must be 0 on average."""
    r, excess = rng(9), []
    for _ in range(400):
        d = [r.normal(0, 0.04, n) for n in (5, 5, 5, 5, 1, 1, 1, 1)]
        t = {f"s{k}": {a: {f"{m} {g}": x * (a == "M-drift") * (g == "post") for m in ("mcc", "mcsc", "coverage") for g in ("pre", "post")} | {"maintained": x + 1, "coverage pre": x + 1} for a in ARMS} for k, x in enumerate(d)}
        got = analysis.further(t)["hypotheses"]["HR"]
        excess.append(got["sd between streams"])
    raw = np.sqrt(0.04**2 * np.mean([1 / 5, 1]))
    assert np.mean(excess) < 0.4 * raw  # truncation at 0 leaves a little


def test_interval_over_streams_covers_the_truth():
    """1,000 made-up studies with spread between streams and between seeds: 95% of the intervals hold the true value."""
    r, hit = rng(6), 0
    d = 0.04 + r.normal(0, 0.03, (1000, 8, 1)) + r.normal(0, 0.04, (1000, 8, 5))
    zero = {f"{m} {g}": np.zeros(5) for m in ("mcc", "mcsc") for g in ("pre", "post")} | {"coverage pre": np.ones(5), "maintained": np.ones(5)}
    for study in d:
        tables = {f"s{k}": dict.fromkeys(ARMS, zero) | {"M-drift": zero | {"mcc post": x}} for k, x in enumerate(study)}
        lo, hi = analysis.further(tables)["hypotheses"]["HR"]["ci95"]
        hit += lo < 0.04 < hi
    assert abs(hit / 1000 - 0.95) < 3 * np.sqrt(0.95 * 0.05 / 1000)


def test_no_wider_claim_without_the_further_streams():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    assert analysis.synthesise_direction(s, "HR")["wider"]["second dataset"]
    s["SC6"]["further"] = repeated("SC6", stale=0.02, groups={"wd": 0.0}, sd=0.02)  # the effect was one of that stream alone
    primary, _, text = headline(s)
    d = primary["directions"]["HR"]
    assert d["meets"] == POSITIVE and not d["wider"]["second dataset"] and d["wider"]["natural"] and d["wider"]["not confirmed"] == ["SC6"]
    assert "CSE-CIC-IDS2018, there confirmed" not in next(x for x in text if x.startswith("Pattern "))
    assert any(x.startswith("HR: SC6 showed it on its own stream, but its further streams did not confirm it.") for x in text)
    own = " ".join(claims.scenario("SC6", s["SC6"]))
    assert "HR, positive, was shown on the one stream of SC6. The further streams did not confirm it (" in own and "Not confirmed is not refuted" in own
    assert "point the other way" not in own and "holds for the one stream" not in own
    # further streams that contradict: said beside the scenario and in the headline (11.7)
    s["SC6"]["further"] = repeated("SC6", stale=0.05, groups={"wd": -0.06}, sd=0.02)
    primary, _, text = headline(s)
    assert primary["directions"]["HR"]["wider"]["reversed"] == ["SC6"] and any(x.startswith("HR: the further streams of SC6 point the other way") for x in text)
    assert "They point the other way, with an interval that leaves out 0." in " ".join(claims.scenario("SC6", s["SC6"]))
    s["SC6"].pop("further")
    assert not analysis.synthesise_direction(s, "HR")["wider"]["second dataset"]


def test_a_claim_of_dominance_says_what_the_further_streams_confirm():
    """They have to confirm the recovery and the order of withdrawal and addition (8.7). Whether withdrawal has the
    largest share there as well is another matter, and is said."""
    s = world(dict.fromkeys(POOLED, 0.08), sd=0.01)
    primary, _, text = headline(s)
    said = next(x for x in text if x.startswith("Most of"))
    assert "there confirmed on further streams, as far as the recovery and the order of withdrawal and addition go" in said
    there = [x for x in text if x.startswith("Division among the operator groups on the further streams of")]
    assert len(there) == 3 and all(x.endswith("There, too, withdrawal has the largest share, and measurably more than half.") for x in there)
    s["SC6"]["further"] = repeated("SC6", stale=0.12, groups={"wd": 0.03, "add": -0.01, "cr": 0.08}, sd=0.01)
    primary, _, text = headline(s)
    assert primary["dominance"]["most"] and primary["dominance"]["wider"]["second dataset"]  # the rule of the protocol is met
    there = next(x for x in text if x.startswith("Division among the operator groups on the further streams of SC6"))
    assert there.endswith("There the largest share is that of confidence refresh, not of withdrawal.")
    phi = {g: np.mean([np.mean(analysis.shapley_values(t)[0][g]) for t in tables_of("SC6", stale=0.12, groups={"wd": 0.03, "add": -0.01, "cr": 0.08}, sd=0.01)]) for g in GROUPS}
    got = s["SC6"]["further"]["attribution"]["shapley"]
    assert {g: r["mean"] for g, r in got.items()} == pytest.approx(phi) and all(r["n"] == 8 for r in got.values())
    assert "Division among the operator groups on the further streams (Shapley" in " ".join(claims.scenario("SC6", s["SC6"]))
    s["SC6"]["further"] = repeated("SC6", stale=0.12, groups={"wd": 0.04, "re": 0.03, "cr": 0.03}, sd=0.01)
    there = next(x for x in headline(s)[2] if x.startswith("Division among the operator groups on the further streams of SC6"))
    assert there.endswith("There, too, withdrawal has the largest share, but not measurably more than half.")


def test_streams_that_speak_against_a_result_are_not_called_too_few():
    a = studied("SC6", 12, stale=0.08, groups={"wd": 0.06}, sd=0.02)
    assert a["hypotheses"]["H3"]["outcome"] == "equivalent"
    apart = analysis.further({x: table(rng(400 + k), n=5, stale=0.08, groups={"wd": 0.06}, per=0.14, sd=0.02) for k, x in enumerate(FURTHER["SC6"])})
    assert apart["hypotheses"]["H3"]["ci90"][1] < -0.03
    text = claims.further("SC6", a | {"further": apart})
    assert next(x for x in text if x.startswith("H3, equivalent")).endswith("Their 90% interval lies wholly outside the margin.")
    assert not any("not refuted" in x and "H3," in x for x in text)
    # one result contradicted, another one only not confirmed: the remark names the second
    mixed = claims.further("SC6", a | {"further": repeated("SC6", stale=0.0, groups={"wd": -0.06}, sd=0.02)})
    assert any(x.startswith("HR, positive, was shown") and "They point the other way" in x for x in mixed)
    # two arms further apart than the margin are not "trivially equivalent", also if neither gains
    lost = analysis.further({x: table(rng(400 + k), n=5, stale=0.08, groups={"wd": 0.0}, per=-0.14, sd=0.02) for k, x in enumerate(FURTHER["SC6"])})
    said = next(x for x in claims.further("SC6", a | {"further": lost}) if x.startswith("H3, equivalent"))
    assert lost["hypotheses"]["H3"]["ci90"][0] > 0.03 and said.endswith("wholly outside the margin.") and "trivial" not in said
    remark = next(x for x in mixed if "Not confirmed is not refuted" in x)
    assert "HR" not in remark.split(":")[0] and "H3" in remark.split(":")[0]
    # no usable further run at all: said for every result that needed them (8.4)
    nothing = claims.further("SC6", a | {"further": analysis.further(dict.fromkeys(FURTHER["SC6"]))})
    assert "HR, positive, was shown on the one stream of SC6. The further streams did not confirm it (no usable run)." in nothing


def test_what_is_constant_over_streams_is_not_said_of_seeds():
    r = {"mean": 0.05, "ci95": [0.04, 0.06], "constant": {"SC6": 0.0, "SC2": 0.0}}
    assert claims._pooled(r, ["SC6"]).endswith("(without SC6 with 0 in every further stream, SC2 with 0 in every seed)")


def test_one_stream_per_scenario_is_said_with_every_wider_claim():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    primary, before, _ = headline(s)
    primary["directions"]["HR"]["wider"]["second dataset"] = False  # only the natural traffic supports it
    text = claims.scope(["HR"], primary, before)
    assert "natural traffic" in text and "constructed streams from" not in text and "each scenario on CIC-IDS2017 is one stream" in text
    primary["directions"]["HR"]["wider"]["natural"] = False
    assert "is one stream" not in claims.scope(["HR"], primary, before)


def test_too_few_or_idle_further_streams_confirm_nothing():
    few = repeated("SC6", streams=5, stale=0.08, groups={"wd": 0.06}, sd=0.02)
    assert few["hypotheses"]["HR"]["status"] == "too few streams" and len(few["without a usable run"]) == 3
    a = studied("SC6", 12, stale=0.08, groups={"wd": 0.06}, sd=0.02)
    assert analysis.confirmed(a, "HR", POSITIVE) and not analysis.confirmed(a, "HR", NEGATIVE) and analysis.confirmed(a, "H3", "equivalent")
    assert not analysis.confirmed(a | {"further": few}, "HR", POSITIVE)
    tables = {x: table(rng(k), n=5, stale=0.08, groups={"wd": 0.06}) for k, x in enumerate(FURTHER["SC6"])}
    for t in tables.values():
        t["M-drift"]["maintained"][:3] = 0
    idle = analysis.further(tables)
    assert idle["hypotheses"]["HR"]["status"] == "not evaluable" and idle["hypotheses"]["H1"]["status"] == "tested"
    assert "On the further streams, HR: not evaluable (the drift signal did not lead to maintenance)." in claims.further("SC6", a | {"further": idle})
    nothing = analysis.further(dict.fromkeys(FURTHER["SC6"]))
    assert not analysis.confirmed({"further": nothing}, "HR", POSITIVE) and "0 of the 40 planned runs are usable" in claims.further("SC6", a | {"further": nothing})[0]


def test_further_streams_in_which_nothing_happened_confirm_nothing():
    a = studied("SC6", 12, stale=0.08, groups={"wd": 0.06}, sd=0.02)
    # equivalence without a gain in the further streams is trivial there, as it is in the scenario (8.4, 4)
    calm = repeated("SC6", sd=0.02)
    assert calm["hypotheses"]["H3"]["ci90"][1] < 0.03 and not analysis.confirmed(a | {"further": calm}, "H3", "equivalent")
    assert "so equivalence would be trivial" in " ".join(claims.further("SC6", a | {"further": calm}))
    # eight equal means show no equivalence
    t = table(rng(1), n=5, stale=0.08, groups={"wd": 0.06}, sd=0.02)
    equal = analysis.further(dict.fromkeys(FURTHER["SC6"], t))
    assert equal["hypotheses"]["H3"]["se"] == 0 and not analysis.confirmed(a | {"further": equal}, "H3", "equivalent")
    # H5 on rules that were never maintained is not about the maintained hybrid (8.2)
    loss = {"stale": 0.10, "groups": {"wd": 0.03}, "neural": 0.0, "sd": 0.02}
    b, tables = studied("SC6", 13, **loss), {x: table(rng(300 + k), n=5, **loss) for k, x in enumerate(FURTHER["SC6"])}
    assert b["hypotheses"]["H5"]["outcome"] == NEGATIVE and analysis.confirmed(b | {"further": analysis.further(tables)}, "H5", NEGATIVE)
    for x in tables.values():
        x["M-drift"]["maintained"][:] = 0
    idle = b | {"further": analysis.further(tables)}
    assert idle["further"]["hypotheses"]["H5"]["status"] == "tested" and not analysis.confirmed(idle, "H5", NEGATIVE)
    assert "and confirms nothing" in " ".join(claims.further("SC6", idle))


def test_further_streams_confirm_only_the_same_comparison():
    """HR and H2 are 'over frozen rules' only where there were rules (8.2, 11.7)."""
    s, tables = world(dict.fromkeys(POOLED, 0.06), sd=0.02), {}
    for scenario in ("SC6", "SC7"):
        tables = {x: table(rng(600 + k), n=5, stale=0.08, groups={"wd": 0.06}, sd=0.02) for k, x in enumerate(FURTHER[scenario])}
        for t in tables.values():
            t["F"]["coverage pre"][:] = 0.001
        s[scenario]["further"] = analysis.further(tables)
    a = s["SC6"]
    assert a["further"]["hypotheses"]["HR"]["status"] == "tested" and a["further"]["hypotheses"]["H1"]["status"] == "not evaluable"
    assert not any(analysis.confirmed(a, h, a["hypotheses"][h]["outcome"]) for h in ("HR", "H2")) and analysis.confirmed(a, "H3", "equivalent")
    own = " ".join(claims.scenario("SC6", a))
    assert "The further streams cannot confirm it, because there the comparison is not with frozen rules, but with a detector with almost no initial rules" in own
    assert "On the further streams, H1: not evaluable (no effective initial rule layer)." in own and "confirm the outcome of H3" in own
    primary, _, text = headline(s)
    assert primary["directions"]["HR"]["meets"] == POSITIVE and not primary["directions"]["HR"]["wider"]["second dataset"]
    assert any(x.startswith("HR: SC6 showed it on its own stream, but its further streams cannot confirm it, because there the comparison") for x in text)
    # if both lacked rules, it is the same comparison again
    t = table(rng(12), stale=0.08, groups={"wd": 0.06}, sd=0.02)
    t["F"]["coverage pre"][:] = 0.001
    assert analysis.confirmed(analysis.analyse(t) | {"further": a["further"]}, "HR", POSITIVE)


def test_streams_without_maintenance_neither_confirm_nor_contradict_h5():
    s = {x: studied(x, 20 + i, groups={"wd": 0.06}, neural=-0.05, sd=0.02) for i, x in enumerate(POOLED)}
    tables = {x: table(rng(700 + k), n=5, groups={"wd": 0.06}, neural=0.10, sd=0.02) for k, x in enumerate(FURTHER["SC5"])}
    for t in tables.values():
        t["M-drift"]["maintained"][:] = 0
    s["SC5"]["further"] = analysis.further(tables)
    primary, _, text = headline(s)
    assert primary["directions"]["H5"]["meets"] == POSITIVE and primary["directions"]["H5"]["wider"]["reversed"] == ["SC5"]
    said = next(x for x in text if x.startswith("H5: the further streams of SC5 point the other way"))
    assert "But there the rules were mostly not maintained, so they answer another question." in said and "against the claim" not in said
    # the mirror case: maintained there, but not on the scenario's own stream
    t = table(rng(12), groups={"wd": 0.06}, neural=0.10, sd=0.02)
    t["M-drift"]["maintained"][:] = 0
    b = analysis.analyse(t) | {"further": repeated("SC6", groups={"wd": 0.06}, neural=0.10, sd=0.02)}
    assert b["hypotheses"]["H5"]["outcome"] == NEGATIVE and not analysis.confirmed(b, "H5", NEGATIVE)
    said = claims.further("SC6", b)
    assert "cannot confirm it, because on its own stream the rules were mostly not maintained" in " ".join(said)
    assert "Not confirmed is not refuted." in said


def test_one_further_stream_gives_no_interval_and_no_word_on_gains():
    a = studied("SC6", 12, stale=0.08, groups={"wd": 0.06}, sd=0.02)
    one = analysis.further({x: table(rng(1), n=5, stale=0.08, groups={"wd": 0.06}, sd=0.02) if not k else None for k, x in enumerate(FURTHER["SC6"])})
    text = " ".join(claims.further("SC6", a | {"further": one}))
    assert "H3, equivalent, was shown on the one stream of SC6. The further streams did not confirm it (too few streams)." in text and "trivial" not in text


def test_what_a_constant_value_is_constant_over():
    say = claims._value
    assert say(analysis.estimate([0.063] * 8), "stream") == "+0.063 in every stream" and say(analysis.estimate([0.063] * 3)) == "+0.063 in every seed"
    assert say(analysis.estimate([0.063])) == "+0.063 from one seed, without an interval" and say(analysis.estimate([])) == "no value"
    a = analysis.analyse(table(rng(5), sd=0.4))
    a |= {"across": analysis.across({"SC2": a})["SC2"]}
    assert claims.whole_study(a)[0].startswith("Adjusted over all six") and "no test of this scenario rejects" in claims.whole_study(a)[0]


def test_lost_runs_and_the_deciding_interval_are_reported():
    a = studied("SC6", 12, stale=0.08, groups={"wd": 0.06}, sd=0.02)
    tables = {x: table(rng(70 + k), n=5, stale=0.08, groups={"wd": 0.06}, sd=0.03) for k, x in enumerate(FURTHER["SC6"])}
    for x in list(tables)[:4]:
        tables[x] = {arm: {k: v[:1] for k, v in c.items()} for arm, c in tables[x].items()}
    text = claims.further("SC6", a | {"further": analysis.further(tables)})
    assert "24 of the 40 planned runs are usable" in text[0]
    assert text[0].count("90% interval [") == 2  # H3 and H3m are decided by it (11.7)
    void = analysis.analyse(table(rng(5), n=30, stale=0.08, groups={"wd": 0.06}, sd=0.02), 40) | {"further": a["further"]}
    said = " ".join(claims.scenario("SC6", void))  # a void scenario is still described (8.6)
    assert "Further streams: 8 of 8" in said and "confirm" not in said


def test_the_synthesis_over_the_further_streams():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    found = analysis.synthesise_over_streams(s)
    assert found["HR"]["over streams"] == ["SC5", "SC6", "SC7"] and found["HR"]["meets"] == POSITIVE and found["H3"]["within the margin"]
    r = s["SC6"]["further"]["hypotheses"]["HR"]
    plain = analysis.consistent_direction({x: s[x]["hypotheses"]["HR"] for x in ("SC2", "SC3", "SC4")} | {x: s[x]["further"]["hypotheses"]["HR"] for x in ("SC5", "SC6", "SC7")})
    assert found["HR"]["pooled"] == plain["pooled"] and r["n"] == 8
    s["SC6"]["further"] = repeated("SC6", streams=5, stale=0.08, groups={"wd": 0.06}, sd=0.02)  # too few: its own stream stays
    found = analysis.synthesise_over_streams(s)
    text = " ".join(claims.over_streams(found))
    assert found["HR"]["one stream only"] == {"SC6": "too few streams"} and "SC5, SC7 enter with the mean of their further streams" in text and "sets no headline" in text
    assert "because too few further streams have a usable run: H1: SC6; HR: SC6" in text and claims.over_streams({"HR": found["HR"] | {"over streams": []}}) == []


def test_the_synthesis_over_streams_says_who_is_missing_and_why():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.02)
    tables = {x: table(rng(500 + k), n=5, stale=0.08, groups={"wd": 0.06}, sd=0.02) for k, x in enumerate(FURTHER["SC5"])}
    for t in tables.values():
        t["M-drift"]["maintained"][:] = 0
    s["SC5"]["further"] = analysis.further(tables)  # 40 of 40 runs are usable, and nothing was maintained
    void = analysis.analyse(table(rng(5), n=30, stale=0.08, groups={"wd": 0.06}, sd=0.02), 40)
    s["SC6"] = void | {"further": s["SC6"]["further"]}
    text = claims.over_streams(analysis.synthesise_over_streams(s))
    assert any(x.startswith("With their own stream only, because the hypothesis is not evaluable on their further streams: HR: SC5") for x in text)
    assert not any("too few further streams" in x for x in text) and "H1: SC6; HR: SC6" in next(x for x in text if x.startswith("Left out here as in the primary synthesis"))
    # without a synthesis no rule is reported as met or missed
    few = analysis.synthesise_over_streams({x: s[x] for x in ("SC5", "SC7")})
    text = " ".join(claims.over_streams(few))
    assert "H3: no synthesis" in text and "not within" not in text and "this gives" not in text


def test_estimands_without_the_rows_that_training_knew():
    t = table(rng(4), n=10, stale=0.06, groups={"wd": 0.05}, sd=0.01)
    for c in t.values():
        for g in ("pre", "post"):
            c |= {f"new rows {g}, {m}": c[f"{k} {g}"] - 0.1 for m, k in (("mcc at the region's share", "mcc"), ("mcsc", "mcsc"))}
            c |= {k: np.full(10, v) for k, v in ((f"new rows {g}, rows", 30.0), (f"rows {g}", 120.0), (f"new rows {g}, attacks", 3.0), (f"attacks {g}", 20.0))}
    t["M-drift"]["new rows post, mcc at the region's share"] -= 0.05  # the gain was recognition only
    got = analysis.secondary(t)["the estimands on rows unlike any training row"]
    plain = {h: analysis.estimate(d) for h, d in analysis.estimands(t).items()}
    assert got["H1"]["mean"] == pytest.approx(plain["H1"]["mean"]) and got["HR"]["mean"] == pytest.approx(plain["HR"]["mean"] - 0.05)
    assert got["share of rows"]["post"]["all"]["mean"] == 0.25
    said = claims.new_rows(got)[0]
    assert "27.0% of the benign rows and 15.0% of the attack rows remain before the change, and 27.0% of the benign rows and 15.0% of the attack rows after it" in said
    assert "HR " in said and "MCC depends on that share" in said and claims.new_rows({}) == []


def test_holm_over_all_scenarios_covers_both_families():
    s = {x: analysis.analyse(table(rng(i), stale=0.02, mcsc={"wd": 0.002 + 0.002 * i}, sd=0.05)) for i, x in enumerate(POOLED)}
    got = analysis.across(s)
    p = {(x, h): s[x]["hypotheses"][h]["p"] for x in POOLED for h in analysis.FAMILY_B}
    order, still = sorted(p, key=p.get), True
    for i, (x, h) in enumerate(order):
        still = still and p[x, h] <= 0.05 / (12 - i)
        assert got[x][h]["rejected"] == still
    kept = [k for k in p if got[k[0]][k[1]]["rejected"]]
    assert 0 < len(kept) < sum(s[x]["hypotheses"][h]["holm"]["rejected"] for x, h in p)  # it does make a difference here


def test_labels_from_an_interval_are_outside_the_adjustment():
    a = studied("SC6", 3, stale=0.08, groups={"wd": 0.08}, per=0.0, sd=0.02)
    assert a["hypotheses"]["H3"]["outcome"] == "superior"
    got = {h: {"rejected": False, "p_adjusted": 1.0} for h in a["hypotheses"]}
    assert "H3 superior" in claims.whole_study(a | {"across": got})[0] and "no test of this scenario rejects" in claims.whole_study(a | {"across": got})[0]


def test_holm_over_all_scenarios():
    """30 and 12 tests, whatever was run; never more than what a scenario rejects by itself."""
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.04)
    s["SC3"] = analysis.analyse(table(rng(3), stale=0.018, sd=0.05))
    s.pop("SC4")
    got = analysis.across(s)
    p = {(x, h): s[x]["hypotheses"][h]["p"] if x in s else 1.0 for x in POOLED for h in analysis.FAMILY_A}
    order, still = sorted(p, key=p.get), True
    for i, (x, h) in enumerate(order):  # Holm written out a second time
        still = still and p[x, h] <= 0.05 / (30 - i)
        assert got[x][h]["rejected"] == still
        assert not still or s[x]["hypotheses"][h]["holm"]["rejected"]
    assert not any(r["rejected"] for r in got["SC4"].values())
    assert s["SC3"]["hypotheses"]["H1"]["holm"]["rejected"] and not got["SC3"]["H1"]["rejected"]
    text = claims.whole_study(s["SC3"] | {"across": got["SC3"]})[0]
    assert text.startswith("Adjusted over all six confirmatory scenarios as well") and "H1" in text


def test_other_attacks_stand_beside_the_scenario():
    t = table(rng(7), n=10, stale=0.12, groups={"wd": 0.10}, sd=0.02)
    quiet = table(rng(8), n=10, stale=-0.05, groups={"wd": -0.02}, sd=0.02)
    found = {"botnet": {"blocked": analysis.blocked(quiet), "hypotheses": analysis.beside_original(quiet, t)}}
    text = claims.other_attacks(found)
    assert text[0].startswith("With botnet as the new attack, 10 seeds: H1 -0.0") and "The sign differs for H1, HR" in text[0]
    assert all(f"{h} " in text[0] for h in ("H2", "H5", "H2m", "H3m")) and text[0].count("(scenario: ") == 7  # beside the scenario (11.8)
    assert claims.other_attacks({"hoic": None}) == ["With hoic as the new attack: no usable run."]
    assert claims.other_attacks({}) == []


# ---------------------------------------------------------------- what the fifth reading missed in the sentences
def test_the_interval_that_matches_the_test_stands_beside_the_other():
    a = analysis.analyse(table(rng(21), stale=0.06, groups={"wd": 0.03, "add": 0.03}, sd=0.04))
    r = a["hypotheses"]["H5"]
    assert r["outcome"] == NOT_SHOWN and r["test_interval"]["level"] == 0.975  # H2 stopped the procedure at 0.025
    text = claims.scenario("SC2", a)
    said = next(x for x in text if "No detection loss against the detector alone was shown" in x)
    assert "the interval that matches the test, 97.5%, is [" in said
    every = next(x for x in text if x.startswith("Every tested hypothesis: "))
    assert all(f"{h} " in every for h in a["hypotheses"]) and "H1 positive, +0.0" in every


def test_shares_are_given_whatever_the_rule_says_and_name_what_was_not_pooled():
    s = world(dict(zip(POOLED, (0.08, -0.08, 0.08, -0.08, 0.08, -0.08))), sd=0.02)
    primary, _, text = headline(s)
    assert primary["directions"]["H2"]["meets"] is None
    assert any(x.startswith("Withdrawal against addition, in Shapley credit for MCC, is heterogeneous or inconclusive (") for x in text)
    shares = next(x for x in text if x.startswith("Division of the difference between maintained and frozen rules"))
    assert "Reactivation can act only on rules that another group has withdrawn" in shares
    zero = {"n": 40, "missing": 0, "mean": 0.0, "sd": 0.0, "se": 0.0, "ci95": [0.0, 0.0]}
    s["SC5"]["attribution"]["shapley"]["re"] = zero
    assert "(without SC5 with 0 in every seed)" in claims.four_shares(analysis.synthesise(s)["dominance"])
    for x in s.values():
        x["attribution"]["shapley"]["re"] = zero
    assert "varies in fewer than three scenarios (SC2 0, SC3 0" in claims.four_shares(analysis.synthesise(s)["dominance"])


def test_why_an_equivalence_was_missed_and_where_maintenance_lost():
    s = world(dict.fromkeys(POOLED, 0.06), sd=0.03)
    s["SC4"] = analysis.analyse(table(rng(5), sd=0.03, groups={"wd": 0.06}, per=0.0))
    text = next(x for x in headline(s)[2] if x.startswith("Whether signal-timed and scheduled maintenance are equivalent within ±0.03 MCC"))
    assert "90% interval [" in text and "in SC4" in text and "one of the two was better by its own test in SC4" in text
    worse = headline({k: studied(k, i + 90, stale=0.05, groups={"wd": -0.10}, sd=0.02) for i, k in enumerate(POOLED)})[2]
    said = next(x for x in worse if x.startswith("Timing rule maintenance"))
    assert "showed no measurable gain" in said and "signal-timed maintenance made it worse in SC2, SC3, SC4, SC5, SC6, SC7." in said


def test_small_values_keep_their_sign_and_size():
    assert claims._ends([0.0002, 0.0801]) == "[+2e-04, +0.080]" and claims._ends([-0.00004, 0.0]) == "[-4e-05, 0]"


def test_no_measurable_effect_does_not_hide_a_loss():
    """Maintenance lowers rule coverage as much on either timing: equivalent, no gain, and a loss that is said."""
    text = " ".join(claims.scenario("SC2", analysis.analyse(table(rng(81), stale=0.08, groups={"wd": 0.06}, mcsc={"wd": -0.10}, sd=0.02))))
    assert "maintenance itself showed no measurable gain in it" in text and "no measurable effect" not in text
    assert "Against frozen rules, signal-timed maintenance made it worse (-0." in text and "Against frozen rules, scheduled maintenance made it worse (-0." in text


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
    f = analysis.factor({a: dict(t[a]) for a in ("N", "F", "M-drift", "M-per")}, t)
    assert f["mcc"]["M-drift, level minus reference"]["mean"] == 0 and f["H1"]["level minus reference"]["mean"] == 0
    # a factor that leaves N alone: its contrasts with N are given (RQ5), its own change of 0 is not
    level = {"N": t["N"]} | {a: {k: v + 0.01 for k, v in t[a].items()} for a in ("F", "M-drift", "M-per")}
    f = analysis.factor(level, t)
    assert f["mcc"]["M-drift - N, level minus reference"]["mean"] == pytest.approx(0.01) and f["H1"]["level minus reference"]["mean"] == pytest.approx(0, abs=1e-12)
    assert "N, level" not in f["mcc"] and "N - F, level" in f["mcc"]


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
