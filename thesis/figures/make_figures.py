"""Draws the SVG charts of the thesis in this folder (lit-…: Chapter 2; impl-…: Chapter 5; run-hours and res-…: Chapter 6; disc-…: Chapter 7; most others: Chapter 4).

Run:  python make_figures.py        (needs numpy, scipy, matplotlib)

The charts res-… and disc-… show the results of the study, read from results/*.json (one half of disc-last-word is a calculation). Every other chart shows a calculation from the design, an invented example,
a count of raw data rows, values published in a cited work, a measurement on made-up traffic, or computing times; its caption in the thesis says which.
Sources: docs/study-protocol.md, version 1.4; for Chapter 2, the works named in the captions.
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from scipy import stats

OUT = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
INK, MUTED, GRID, PALE = "#191919", "#666666", "#e4e4e4", "#d9d9d9"
plt.rcParams.update({
    "svg.fonttype": "path", "svg.hashsalt": "thesis", "font.size": 10, "font.family": "DejaVu Sans",
    "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK, "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.axisbelow": True, "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "legend.frameon": False, "figure.facecolor": "white", "savefig.facecolor": "white", "lines.linewidth": 2})
Z = stats.norm.ppf(0.95)
B = 40_000                       # boundary of the constructed scenarios


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".svg"), bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)


def wilson(p, n, sign):
    return (p + Z**2 / (2 * n) + sign * Z * np.sqrt(p * (1 - p) / n + Z**2 / (4 * n * n))) / (1 + Z**2 / n)


def kfmt(ax, axis="x"):
    f = matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}")
    (ax.xaxis if axis == "x" else ax.yaxis).set_major_formatter(f)


def boundary(ax, x=B, text="boundary", y=1.02):
    ax.axvline(x, color=MUTED, lw=1.5, ls=(0, (6, 4)), zorder=5)
    ax.text(x, y, text, transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=8.5, color=MUTED)


def fusion_regions():
    fig, axs = plt.subplots(1, 2, figsize=(9.4, 4.3), sharey=True)
    c = np.linspace(.5, 1, 200)
    for ax, kind in zip(axs, ("attack", "benign")):
        if kind == "attack":           # fused = .5p + .5c >= .5  <=>  p >= 1 - c
            ax.fill_betweenx(c, .5, 1, color="#cce3fd"); ax.fill_betweenx(c, 1 - c, .5, color="#f9b899")
            ax.fill_betweenx(c, 0, 1 - c, color="#e9e9e9")
            ax.text(.75, .62, "Rule and detector\nagree: attack", ha="center", fontsize=9)
            ax.text(.345, .86, "Rule overrules:\nattack", ha="center", fontsize=9)
            ax.text(.02, .54, "Detector overrules:\nbenign", ha="left", fontsize=9)
            bar, pts = .80, [(.80, .85), (.30, .85), (.10, .85)]
        else:                          # rule score = 1 - c; fused >= .5  <=>  p >= c
            ax.fill_betweenx(c, 0, .5, color="#cce3fd"); ax.fill_betweenx(c, .5, c, color="#f9b899")
            ax.fill_betweenx(c, c, 1, color="#e9e9e9")
            ax.text(.25, .62, "Rule and detector\nagree: benign", ha="center", fontsize=9)
            ax.text(.665, .86, "Rule overrules:\nbenign", ha="center", fontsize=9)
            ax.text(.98, .54, "Detector overrules:\nattack", ha="right", fontsize=9)
            bar, pts = .98, [(.80, .985), (.99, .985)]
        ax.axhline(bar, color=MUTED, lw=1.5, ls=(0, (6, 4)))
        ax.text(.01 if kind == "attack" else .01, bar - .006, f"admission bar {bar:.2f}", fontsize=8.5, color=MUTED, va="top")
        ax.scatter(*zip(*pts), s=48, color=INK, edgecolor="white", linewidth=1.5, zorder=6, clip_on=False)
        ax.set(title=f"The rule says {kind}", xlabel="Detector's score", xlim=(0, 1), ylim=(.5, 1)); ax.grid(False)
    axs[0].set_ylabel("Rule's confidence c"); fig.tight_layout(); save(fig, "fusion-regions")


def lambda_band():
    lam = np.linspace(.5, 1, 200); t = .5
    lo = lambda l, c: (t - (1 - l) * c) / l            # attack rule with confidence c wins from here up to t
    hi = lambda l, c: (t - (1 - l) * (1 - c)) / l      # benign rule with confidence c wins from t up to here
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    ax.fill_between(lam, t, hi(lam, .98), color=BLUE, alpha=.25, lw=0); ax.plot(lam, hi(lam, .98), color=BLUE)
    ax.fill_between(lam, lo(lam, .80), t, color=ORANGE, alpha=.25, lw=0); ax.plot(lam, lo(lam, .80), color=ORANGE)
    for l in (.5, .7, .9):
        ax.axvline(l, color=MUTED, lw=1, ls=(0, (2, 3)))
        ax.scatter([l, l], [hi(l, .98), lo(l, .80)], color=[BLUE, ORANGE], s=44, edgecolor="white", linewidth=1.5, zorder=5, clip_on=False)
        ax.annotate(f"{hi(l,.98):.2f}", (l, hi(l, .98)), (7, 4), textcoords="offset points", fontsize=9)
        ax.annotate(f"{lo(l,.80):.2f}", (l, lo(l, .80)), (7, -13), textcoords="offset points", fontsize=9)
    ax.axhline(t, color=INK, lw=1); ax.text(1.005, t, "threshold 0.5", va="center", fontsize=8.5, color=MUTED)
    ax.text(.515, .60, "a benign rule turns\nthese attack\ndecisions around", fontsize=8.5)
    ax.text(.515, .33, "an attack rule turns\nthese benign\ndecisions around", fontsize=8.5)
    ax.set(xlabel="Weight of the detector, λ", ylabel="Detector's score", ylim=(0, 1.03), xlim=(.5, 1)); save(fig, "authority-by-lambda")


def wilson_support():
    n = np.arange(1, 1001); lb = wilson(1.0, n, -1)
    fig, ax = plt.subplots(figsize=(7.6, 3.9)); ax.plot(n, lb, color=BLUE)
    for y, s in ((.80, "attack-rule precision, 0.80"), (.90, "fidelity, 0.90"), (.98, "benign-rule precision, 0.98")):
        ax.axhline(y, color=MUTED, lw=1.5, ls=(0, (6, 4))); ax.text(1.05, y + .008, s, fontsize=8.5, color=MUTED)
    for k in (25, 133):
        ax.scatter([k], [wilson(1.0, k, -1)], s=52, color=BLUE, edgecolor="white", linewidth=1.5, zorder=5)
        ax.annotate(f"{k} rows: {wilson(1.0,k,-1):.3f}", (k, wilson(1.0, k, -1)), (8, -16), textcoords="offset points", fontsize=9)
    ax.set_xscale("log"); ax.set_xticks([1, 10, 25, 133, 1000]); kfmt(ax); ax.minorticks_off()
    ax.set(xlabel="Covered rows, all of them decided correctly (log scale)", ylabel="Wilson 95% lower bound", ylim=(.25, 1.03), xlim=(1, 1000)); save(fig, "wilson-support")


def verdict_zones():
    fig, axs = plt.subplots(1, 2, figsize=(9.4, 4.2)); n = np.geomspace(25, 10_000, 300)
    for ax, bar, (y0, y1), pts, name in ((axs[0], .80, (.6, 1), [(25, 1), (100, .9), (100, .82), (100, .7)], "attack"),
                                         (axs[1], .98, (.94, 1), [(132, 1), (133, 1), (9000, 8850/9000), (9000, 8770/9000)], "benign")):
        p = np.linspace(y0, 1, 1500); L = wilson(p[None], n[:, None], -1); U = wilson(p[None], n[:, None], 1)
        lo = np.array([p[np.argmax(l >= bar)] if (l >= bar).any() else 1.0001 for l in L])     # pass from here
        hi = np.array([p[u < bar][-1] if (u < bar).any() else y0 for u in U])                 # fail up to here
        ax.fill_between(n, np.minimum(lo, 1), 1, color="#9dc8f7", lw=0); ax.fill_between(n, hi, np.minimum(lo, 1), color="#ececec", lw=0)
        ax.fill_between(n, y0, hi, color="#f9b899", lw=0)
        ax.axhline(bar, color=MUTED, lw=1.5, ls=(0, (6, 4))); ax.text(9800, bar, f"bar {bar:.2f} ", ha="right", va="bottom", fontsize=8.5, color=MUTED)
        ax.scatter(*zip(*pts), s=40, color=INK, edgecolor="white", linewidth=1.3, zorder=5, clip_on=False)
        ax.set_xscale("log"); ax.set_xticks([25, 100, 1000, 10_000]); kfmt(ax); ax.minorticks_off(); ax.grid(False)
        ax.set(title=f"{name.capitalize()} rule", xlabel="Covered rows (log scale)", xlim=(25, 10_000), ylim=(y0, 1))
    axs[0].set_ylabel("Observed precision")
    fig.legend(handles=[Patch(color="#9dc8f7", label="Passed"), Patch(color="#ececec", label="Undecided: stays as it is"), Patch(color="#f9b899", label="Failed: demoted")],
               loc="upper center", ncol=3, bbox_to_anchor=(.5, 1.05), fontsize=9)
    fig.tight_layout(); save(fig, "verdict-zones")


def stream_composition():
    e = np.arange(0, 120_001, 2_000); post = e[:-1] >= B; k = (e[:-1] - B) // 2_000 + 1; z = np.zeros(60)
    https_sudden = np.where(post, 450, 0) / 1800
    https_ramp = np.where(~post, 0, np.where(k <= 15, 15 * (2 * k - 1), 450)) / 1800
    q = lambda a, b: np.where(post, b, a).astype(float)
    benign = lambda h: [("other benign traffic", 1 - h, PALE), ("HTTPS", h, VIOLET)]
    fam = lambda a, b, c, new, col: [("DoS Hulk", q(*a), BLUE), (b[2], q(*b[:2]), ORANGE), *c, (new[2], q(*new[:2]), col)]
    P = [("SC1: benign traffic", benign(https_sudden)), ("SC3 and SC6: benign traffic", benign(https_ramp)),
         ("SC2: attacks", fam((.375, .375), (.375, .375, "DDoS"), [("GoldenEye, fully answered", q(.25, 0), YELLOW)], (0, .25, "GoldenEye, not fully answered"), AQUA)),
         ("SC4 and SC7: attacks", fam((.5, .375), (.5, .375, "DDoS"), [], (0, .25, "password guessing (unseen before)"), AQUA))]
    fig, axs = plt.subplots(2, 2, figsize=(9.6, 6.0), sharex=True, sharey=True)
    for ax, (title, parts) in zip(axs.flat, P):
        base = z.copy()
        for name, v, col in parts:
            ax.stairs(base + v, e, baseline=base, fill=True, color=col, lw=0, label=name); base = base + v
        ax.axvline(B, color=INK, lw=1.5, ls=(0, (6, 4))); ax.set_title(title, pad=30); ax.grid(False)
        ax.legend(loc="lower left", bbox_to_anchor=(-.02, 1.0), ncol=2, fontsize=7.8, handlelength=1, columnspacing=1.0, borderpad=0)
        ax.set(xlim=(0, 120_000), ylim=(0, 1)); kfmt(ax); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
        ax.set_xticks([0, 40_000, 70_000, 120_000])
    for ax in axs[1]: ax.set_xlabel("Row of the stream (dashed line: boundary)")
    for ax in axs[:, 0]: ax.set_ylabel("Share")
    fig.tight_layout(); save(fig, "stream-composition")


def timing_example():
    """Table 'One sudden change at row 40,000'; detection at 45,600 is assumed."""
    rows = [("M-per, latest start", [39_999 + 20_000 * i for i in range(4)]), ("M-per, earliest start", [20_000 + 20_000 * i for i in range(4)]),
            ("M-lag", [55_600, 70_600]), ("M-drift", [45_600, 60_600])]
    fig, ax = plt.subplots(figsize=(9.4, 3.9))
    for y, (name, ts) in enumerate(rows):
        for t in ts:
            ax.barh(y, 10_000, left=t, height=.42, color=BLUE, edgecolor="white", linewidth=1.5)
            ax.barh(y, 5_000, left=t + 10_000, height=.42, color="#b6d5f8", edgecolor="white", linewidth=1.5)
            ax.scatter([t + 15_000], [y], marker="D", s=34, color=ORANGE, edgecolor="white", linewidth=1, zorder=6)
    y = len(rows); ax.scatter([45_600, 60_600], [y, y], s=64, color=INK, edgecolor="white", linewidth=1.5, zorder=6)
    ax.set_yticks(range(y + 1), [r[0] for r in rows] + ["Detector is updated"], color=INK); boundary(ax, text="change")
    ax.set(xlim=(0, 120_000), xlabel="Row of the stream", ylim=(-.6, y + .5)); kfmt(ax); ax.grid(axis="y", visible=False)
    ax.legend(handles=[Patch(color=BLUE, label="validation rows arrive"), Patch(color="#b6d5f8", label="waiting for the last labels"),
                       plt.Line2D([], [], marker="D", ls="", color=ORANGE, label="changes are published")], loc="upper center", bbox_to_anchor=(.5, 1.24), ncol=3, fontsize=9)
    save(fig, "timing-example")


def evidence_share():
    t = np.linspace(40_000, 80_000, 801); s = np.clip((t - 45_000) / 10_000, 0, 1)
    fig, ax = plt.subplots(figsize=(7.6, 3.5)); ax.plot(t, s, color=BLUE)
    for x, y, txt, off in ((45_600, .06, "the change is detected: 6%", (12, -2)), (60_600, 1, "follow-up update: 100%", (0, -18))):
        ax.scatter([x], [y], s=56, color=BLUE, edgecolor="white", linewidth=1.5, zorder=5); ax.annotate(txt, (x, y), off, textcoords="offset points", fontsize=9)
    ax.set(xlabel="Row at which an opportunity opens (the change is at row 40,000)", ylabel="Share of the evidence\nfrom after the change", ylim=(0, 1.06), xlim=(40_000, 80_000))
    kfmt(ax); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0)); save(fig, "evidence-share")


def coalitions():
    G = ["add", "wd", "re", "cr"]; from itertools import combinations as C
    pos = {}
    for r in range(5):
        L = list(C(G, r))
        for i, s in enumerate(L): pos[frozenset(s)] = ((i - (len(L) - 1) / 2) * 1.55, r)
    fig, ax = plt.subplots(figsize=(9.4, 5.6)); ax.grid(False); ax.axis("off")
    for s, (x, y) in pos.items():
        for g in G:
            if g not in s:
                x2, y2 = pos[s | {g}]; ax.plot([x, x2], [y, y2], color=PALE, lw=1, zorder=1)
    for s, (x, y) in pos.items():
        dup = "re" in s and not ({"add", "wd"} & s)
        t = "none = F" if not s else ("all = M-drift" if len(s) == 4 else ", ".join(g for g in G if g in s))
        ax.text(x, y, t, ha="center", va="center", fontsize=9.5, zorder=3, color="white" if len(s) in (0, 4) else INK,
                bbox=dict(boxstyle="round,pad=.42", fc=BLUE if len(s) in (0, 4) else ("#f9d3c0" if dup else "#cce3fd"), ec="white", lw=1.5))
    ax.legend(handles=[Patch(color=BLUE, label="arms F and M-drift"), Patch(color="#cce3fd", label="knockout arms"),
                       Patch(color="#f9d3c0", label="knockout arms equal by structure to the same set without “re”")], loc="lower center", bbox_to_anchor=(.5, -.1), ncol=3, fontsize=9)
    ax.set(xlim=(-4.7, 4.7), ylim=(-.35, 4.35)); save(fig, "coalitions")


def shapley_example():
    names = ["Addition and\nrefinement", "Withdrawal", "Reactivation", "Confidence\nrefresh", "Sum"]
    D = [("effect alone", [.04, .06, 0, .01, .11], BLUE), ("effect of removal", [.06, .10, .02, .01, .19], ORANGE), ("Shapley value", [.05, .08, .01, .01, .15], AQUA)]
    fig, ax = plt.subplots(figsize=(8.6, 3.9)); x = np.arange(5)
    for i, (n, v, c) in enumerate(D):
        ax.bar(x + (i - 1) * .26, v, .24, color=c, label=n)
        for a, b in zip(x, v): ax.text(a + (i - 1) * .26, b + .003, f"{b:.2f}", ha="center", fontsize=8.3)
    ax.axhline(.15, color=MUTED, lw=1.5, ls=(0, (6, 4))); ax.text(-.45, .153, "recovery actually obtained: 0.15", fontsize=8.5, color=MUTED)
    ax.set_xticks(x, names, color=INK); ax.set(ylabel="MCC (invented numbers)", ylim=(0, .215)); ax.grid(axis="x", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(.5, 1.15), ncol=3, fontsize=9); save(fig, "shapley-example")


def tost_power_at(sd, n, margin=.03, a=.01):
    df = n - 1; t = stats.t.ppf(1 - a, df); u = (np.arange(4000) + .5) / 4000; s = sd * np.sqrt(stats.chi2.ppf(u, df) / df)
    return np.clip(2 * stats.norm.cdf((margin - t * s / np.sqrt(n)) / (sd / np.sqrt(n))) - 1, 0, None).mean()


def tost_power():
    fig, ax = plt.subplots(figsize=(8.2, 4.1)); sd = np.linspace(.02, .13, 111)
    ramp = {40: "#84b9f3", 60: "#519ced", 80: "#257de0", 100: "#1757ac", 120: "#0e3d7e"}
    for n, c in ramp.items(): ax.plot(sd, [tost_power_at(s, n) for s in sd], color=c, label=f"{n} seeds")
    ax.axhline(.8, color=MUTED, lw=1.5, ls=(0, (6, 4))); ax.text(.1305, .8, "target 0.80", va="center", fontsize=8.5, color=MUTED)
    for n in (40, 120):
        lo, hi = .02, .13
        for _ in range(40):
            m = (lo + hi) / 2; lo, hi = (m, hi) if tost_power_at(m, n) > .8 else (lo, m)
        ax.scatter([lo], [.8], s=48, color=ramp[n], edgecolor="white", linewidth=1.5, zorder=5); ax.annotate(f"SD {lo:.3f}", (lo, .8), (6, 7), textcoords="offset points", fontsize=9)
        print("TOST power 0.80 at", n, "seeds: SD", round(lo, 4))
    ax.set(xlabel="Seed-to-seed standard deviation of the difference (MCC)", ylabel="Chance of showing equivalence", ylim=(0, 1.03), xlim=(.02, .13)); ax.legend(loc="lower left", fontsize=9); save(fig, "tost-power")


def reestimation_simulation():
    sd = ["0.04", "0.05", "0.06", "0.08", "0.10"]
    P = [("False equivalence", [.011, .010, .013, .010, .010], (0, .02), "{:.3f}"), ("Power", [.98, .91, .88, .84, .64], (0, 1.15), "{:.2f}"),
         ("Mean seeds", [40, 46, 61, 100, 118], (0, 140), "{:.0f}"), ("Labelled underpowered", [0, 0, 0, .15, .83], (0, 1.0), "{:.0%}")]
    fig, axs = plt.subplots(1, 4, figsize=(11.2, 3.1))
    for ax, (t, v, yl, f) in zip(axs, P):
        ax.bar(sd, v, .6, color=BLUE); ax.set(title=t, ylim=yl, xlabel="True seed-to-seed SD"); ax.grid(axis="x", visible=False); ax.title.set_fontsize(8.8)
        for i, y in enumerate(v): ax.text(i, y + yl[1] * .02, f.format(y), ha="center", fontsize=8.3)
    axs[0].axhline(.01, color=MUTED, lw=1.5, ls=(0, (6, 4))); axs[1].axhline(.8, color=MUTED, lw=1.5, ls=(0, (6, 4)))
    fig.tight_layout(); save(fig, "reestimation-simulation")


def early_check():
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.2, 3.6), gridspec_kw={"width_ratios": [3, 1.25]}); x = np.arange(3)
    for i, (n, v, c) in enumerate((("40 seeds (chosen)", [98, 84, 55], BLUE), ("10 seeds (first plan)", [5, 1, 0], ORANGE))):
        a.bar(x + (i - .5) * .34, v, .32, color=c, label=n)
        for q, w in zip(x, v): a.text(q + (i - .5) * .34, w + 1.5, f"{w}%", ha="center", fontsize=9)
    a.set_xticks(x, ["SD 0.04", "SD 0.05", "SD 0.06"], color=INK); a.set(title="No effect in either stream:\n“no-go” is right", ylabel="How often the check says “no-go”", ylim=(0, 110)); a.grid(axis="x", visible=False)
    b.bar([0, 1], [2, 36], .5, color=[BLUE, ORANGE]); b.set_xticks([0, 1], ["40 seeds", "10 seeds"], color=INK); b.set(title="5% of seeds carry an effect:\n“no-go” is wrong", ylim=(0, 110)); b.grid(axis="x", visible=False)
    for q, w in ((0, 2), (1, 36)): b.text(q, w + 1.5, f"{w}%", ha="center", fontsize=9)
    a.legend(loc="upper right", fontsize=9); fig.tight_layout(); save(fig, "early-check")


def run_counts():
    T = [("Core design, all arms", 280), ("Latency and capacity modules", 210), ("Corrected 2017 data", 160), ("Further streams", 120), ("Other new attacks", 90), ("Early check", 80)]
    S = [("Core design, 21 arms", 5880), ("Corrected 2017 data", 2880), ("Further streams", 2160), ("Factor modules", 1680), ("Re-scoring for λ = 0.7 and 0.9", 1680), ("Other new attacks", 1620), ("Early check", 160)]
    fig, axs = plt.subplots(1, 2, figsize=(10.6, 3.9))
    for ax, D, t, c in ((axs[0], T, "Neural trajectories (expected main cost)", BLUE), (axs[1], S, "Scorings of rule-layer arms", AQUA)):
        ax.barh([d[0] for d in D][::-1], [d[1] for d in D][::-1], .55, color=c); ax.set_title(t); ax.grid(axis="y", visible=False); kfmt(ax); ax.tick_params(axis="y", colors=INK)
        for i, d in enumerate(D[::-1]): ax.text(d[1], i, f" {d[1]:,}", va="center", fontsize=9)
        ax.set_xlim(0, max(d[1] for d in D) * 1.16)
    fig.tight_layout(); save(fig, "run-counts")


def further_streams():
    """Chance that eight streams of five seeds confirm a true effect (protocol 11.7): simulation with invented normal numbers."""
    from scipy import stats as st
    r, m, n, d = np.random.default_rng(1), 8, 100_000, np.linspace(0, .10, 21); fig, axs = plt.subplots(1, 2, figsize=(10.2, 3.9), sharey=True)
    for ax, seeds in zip(axs, (.04, .06)):
        for between, c in ((0, BLUE), (.02, AQUA), (.04, ORANGE)):
            sd = np.sqrt(between ** 2 + seeds ** 2 / 5); x = r.normal(0, sd, (n, m)); low = x.mean(1) - st.t.ppf(.975, m - 1) * x.std(1, ddof=1) / m ** .5
            p = [(low + e > 0).mean() for e in d]; ax.plot(d, p, color=c, lw=2.2, label=f"{between:.2f}")
        ax.axhline(.8, color=MUTED, lw=1.3, ls=(0, (6, 4))); ax.set(title=f"SD between seeds {seeds:.2f}", xlabel="True mean effect (MCC)", ylim=(0, 1.05), xlim=(0, .1))
    axs[0].set_ylabel("Chance of confirmation"); axs[1].legend(title="SD between streams", loc="lower right", fontsize=9, title_fontsize=9)
    fig.tight_layout(); save(fig, "further-streams")


def equivalence_examples():
    E = [("Equivalent", .004, .005), ("Equivalent, with a\nsmall difference", .014, .004), ("Superior", .045, .010), ("Inferior", -.045, .010), ("Inconclusive", .012, .012)]
    t98, t99 = stats.t.ppf(.99, 39), stats.t.ppf(.995, 39); fig, ax = plt.subplots(figsize=(8.6, 3.9)); ax.axvspan(-.03, .03, color="#eef5fd", zorder=0)
    for i, (n, m, s) in enumerate(E[::-1]):
        a, b, c, d = m - t98 * s, m + t98 * s, m - t99 * s, m + t99 * s
        rej = a > -.03 and b < .03; out = c > 0 or d < 0
        want = {(1, 0): "Equivalent", (1, 1): "Equivalent, with a\nsmall difference", (0, 0): "Inconclusive"}.get((int(rej), int(out)), "Superior" if c > 0 else "Inferior"); assert want == n
        ax.plot([c, d], [i, i], color="#84b9f3", lw=2); ax.plot([a, b], [i, i], color=BLUE, lw=6, solid_capstyle="butt"); ax.scatter([m], [i], s=60, color=INK, edgecolor="white", linewidth=1.5, zorder=5)
    ax.axvline(0, color=INK, lw=1)
    for x in (-.03, .03): ax.axvline(x, color=MUTED, lw=1.5, ls=(0, (6, 4)))
    ax.set_yticks(range(5), [e[0] for e in E[::-1]], color=INK); ax.grid(axis="y", visible=False)
    ax.set(xlabel="MCC(M-drift) − MCC(M-per), invented examples with 40 seeds; shaded: the margin of ±0.03", xlim=(-.085, .085), ylim=(-.6, 4.6))
    ax.legend(handles=[plt.Line2D([], [], color=BLUE, lw=6, label="98% interval (test of equivalence)"), plt.Line2D([], [], color="#84b9f3", lw=2, label="99% interval (direction)")], loc="upper center", bbox_to_anchor=(.5, 1.15), ncol=2, fontsize=9)
    save(fig, "equivalence-examples")


def change_sizes():
    D = [("SC1  HTTPS against other benign traffic, Monday", .53), ("SC3  HTTPS against other benign traffic, Tuesday", .56), ("SC6  HTTPS against other benign traffic, 22 February 2018", .31),
         ("SC2  GoldenEye not fully answered against fully answered", .41), ("SC4  FTP-Patator against DoS Hulk", .84), ("SC7  SSH-BruteForce against DoS Hulk", .78)][::-1]
    M = [("Another day instead", .03, .07), ("HTTPS at its natural share, Tuesday", .12, .12), ("HTTPS at its natural share, Monday", .14, .14)][::-1]
    fig, (a, b) = plt.subplots(2, 1, figsize=(8.8, 5.0), gridspec_kw={"height_ratios": [6, 3]}, sharex=True)
    a.barh([d[0] for d in D], [d[1] for d in D], .55, color=BLUE); a.set_title("New traffic against the traffic it is compared with")
    for i, d in enumerate(D): a.text(d[1], i, f" {d[1]:.2f}", va="center", fontsize=9)
    b.barh([d[0] for d in M], [d[2] for d in M], .5, color=AQUA); b.set_title("Whole benign mix, changed against unchanged")
    for i, d in enumerate(M): b.text(d[2], i, f" {d[1]:.2f} to {d[2]:.2f}" if d[1] != d[2] else f" {d[2]:.2f}", va="center", fontsize=9)
    for ax in (a, b): ax.grid(axis="y", visible=False); ax.tick_params(axis="y", colors=INK); ax.set_xlim(0, 1)
    b.set_xlabel("Median Kolmogorov–Smirnov distance"); fig.tight_layout(); save(fig, "change-sizes")


def supply():
    D = [("SC1  benign without HTTPS, Monday", 326_609, 162_000), ("SC1  HTTPS, Monday", 131_514, 18_000), ("SC3  benign without HTTPS, Tuesday", 287_981, 165_000), ("SC3  HTTPS, Tuesday", 91_389, 15_000),
         ("SC2  benign, Wednesday", 379_437, 180_000), ("SC4  benign, two mornings", 298_243, 180_000), ("SC1–SC4  DoS Hulk", 164_845, 36_500), ("SC1–SC4  DDoS", 128_011, 36_500),
         ("SC2  GoldenEye, fully answered", 5_129, 3_000), ("SC2  GoldenEye, not fully answered", 2_585, 2_000), ("SC4  FTP-Patator", 5_915, 2_000),
         ("SC6  benign without HTTPS", 3_094_609, 165_000), ("SC6  HTTPS", 1_096_487, 15_000), ("SC7  benign", 4_085_297, 180_000), ("SC6, SC7  DoS Hulk", 1_803_160, 19_000), ("SC6, SC7  LOIC-HTTP", 289_328, 19_000), ("SC7  SSH-BruteForce", 94_197, 2_000)][::-1]
    fig, ax = plt.subplots(figsize=(8.8, 5.8))
    for i, (n, av, nd) in enumerate(D):
        assert av > nd; ax.plot([nd, av], [i, i], color=PALE, lw=3, zorder=1); ax.scatter([nd], [i], s=48, color=ORANGE, edgecolor="white", linewidth=1.3, zorder=3); ax.scatter([av], [i], s=48, color=BLUE, edgecolor="white", linewidth=1.3, zorder=3)
        ax.text(av * 1.18, i, f"{av/nd:.1f}×", va="center", fontsize=8.5)
    ax.set_yticks(range(len(D)), [d[0] for d in D], color=INK); ax.set_xscale("log"); ax.set_xlim(1_000, 12_000_000); ax.set_xlabel("Rows (log scale)"); kfmt(ax); ax.minorticks_off(); ax.grid(axis="y", visible=False)
    ax.legend(handles=[plt.Line2D([], [], marker="o", ls="", color=ORANGE, label="needed"), plt.Line2D([], [], marker="o", ls="", color=BLUE, label="available after cleaning")], loc="upper center", bbox_to_anchor=(.4, 1.08), ncol=2, fontsize=9)
    save(fig, "row-supply")


def margin_meaning():
    pi = .10; R = np.linspace(.6, 1, 200)
    def mcc(r, f):
        tp, fn, fp, tn = pi * r, pi * (1 - r), (1 - pi) * f, (1 - pi) * (1 - f); return (tp * tn - fp * fn) / np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    fig, ax = plt.subplots(figsize=(7.8, 4.0))
    for f, c in ((.005, BLUE), (.01, ORANGE), (.02, AQUA)): ax.plot(R, mcc(R, f), color=c, label=f"false-positive rate {f:.1%}")
    r1 = .90; m1 = mcc(r1, .01); r2 = R[np.argmin(abs(mcc(R, .01) - (m1 - .03)))]
    ax.plot([r2, r1, r1], [m1 - .03, m1 - .03, m1], color=INK, lw=1.2); ax.annotate(f"0.03 MCC = {100*(r1-r2):.0f} points of recall", (r1, m1 - .03), (10, -12), textcoords="offset points", fontsize=9)
    print("margin: recall 0.90 ->", round(r2, 3)); ax.legend(fontsize=9, loc="upper left"); ax.set(xlabel="Recall (share of attacks found), 10% attacks", ylabel="MCC", xlim=(.6, 1)); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0)); save(fig, "margin-meaning")


def scenario_anatomy():
    fig, ax = plt.subplots(figsize=(9.6, 2.5)); ax.grid(False)
    for x, w, c, t in ((0, 60, "#d9d9d9", "Training\n60,000 rows"), (60, 20, "#ececec", "Development\n20,000"), (84, 40, "#b6d5f8", "Stream, pre region\n40,000 = 8 windows"), (124, 80, "#6aabf1", "Stream, post region\n80,000 = 16 windows")):
        ax.barh(0, w, left=x, height=.7, color=c, edgecolor="white", linewidth=2); ax.text(x + w / 2, 0, t, ha="center", va="center", fontsize=8.2)
    for i in range(1, 24): ax.plot([84 + 5 * i] * 2, [-.35, -.27], color=INK, lw=.8)
    ax.axvline(124, color=INK, lw=1.5, ls=(0, (6, 4)), ymin=.27, ymax=.86); ax.text(124, .52, "boundary (evaluator only)", ha="center", fontsize=8.5, color=MUTED)
    ax.annotate("", (89, -.55), (84, -.55), arrowprops=dict(arrowstyle="<->", color=INK, lw=1)); ax.text(90, -.55, "label latency: 5,000 rows", va="center", fontsize=8.5)
    ax.set(xlim=(-1, 205), ylim=(-.75, .7)); ax.axis("off"); save(fig, "scenario-anatomy")


def sc5_windows():
    W = json.load(open(os.path.join(OUT, "sc5-counts.json")))["windows"]
    kinds = sorted({k for w in W for k in w[2]} - {"benign"}); print("SC5 types", kinds)
    lab = {"DDoS": "DDoS", "BruteForce": "password guessing", "Reconnaissance": "reconnaissance"}
    col = {"reconnaissance": BLUE, "DDoS": ORANGE, "password guessing": AQUA}; fig, ax = plt.subplots(figsize=(10, 3.7)); base = np.zeros(len(W)); x = np.array([w[0] for w in W]); n = np.array([w[1] for w in W])
    for name in col:
        v = np.array([sum(c for k, c in w[2].items() if lab.get(k) == name) for w in W]) / n
        ax.bar(x, v, n * .86, bottom=base, align="edge", color=col[name], label=name); base += v
    print("SC5 max window share", base.max().round(3), "median", np.median(base).round(3), "windows", len(W))
    ax.axvline(90_000, color=INK, lw=1.5, ls=(0, (6, 4))); ax.text(91_500, .93, "boundary", fontsize=8.5, color=MUTED)
    ax.set(xlim=(0, 443_500), ylim=(0, 1), xlabel="Row of the stream (500 rows = one recorded hour)", ylabel="Attack share of the window"); kfmt(ax); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    ax.grid(axis="x", visible=False); ax.legend(loc="upper right", fontsize=9); save(fig, "sc5-windows")


def sc5_raw_days():
    from datetime import date
    D = json.load(open(os.path.join(OUT, "sc5-counts.json")))["raw_records_per_day"]; d0 = date(2023, 1, 18); fig, ax = plt.subplots(figsize=(10, 3.7))
    x = np.array([(date.fromisoformat(d) - d0).days for d, _ in D]); sat = np.array([date.fromisoformat(d).weekday() == 5 for d, _ in D]); v = np.array([n for _, n in D])
    ax.bar(x[~sat], v[~sat], .8, color=BLUE, label="other days"); ax.bar(x[sat], v[sat], .8, color=ORANGE, label="Saturdays")
    ax.axhline(12_000, color=INK, lw=1.5, ls=(0, (6, 4)), label="kept: at most 12,000 a day (500 an hour)")
    m = [date(2023, 2, 1), date(2023, 2, 15), date(2023, 3, 1), date(2023, 3, 15), date(2023, 4, 1)]; ax.set_xticks([0] + [(k - d0).days for k in m], ["18 Jan", "1 Feb", "15 Feb", "1 Mar", "15 Mar", "1 Apr"])
    for a, b, n in ((date(2023, 2, 4), date(2023, 2, 10), "training"), (date(2023, 2, 17), date(2023, 2, 21), "develop-\nment"), (date(2023, 2, 22), date(2023, 4, 3), "stream")):
        a, b = (a - d0).days - .5, (b - d0).days + .5; ax.plot([a + .2, b - .2], [800_000] * 2, color=INK, lw=2, clip_on=False); ax.text((a + b) / 2, 812_000, n, ha="center", va="bottom", fontsize=8.5)
    kfmt(ax, "y"); ax.grid(axis="x", visible=False); ax.set(ylabel="Records in the file", ylim=(0, 800_000), xlim=(-1, 85)); ax.legend(loc="upper right", fontsize=8.8); save(fig, "sc5-raw-days")


def signed_bars(name, labels, values, xlabel, left, right, fmt):
    fig, ax = plt.subplots(figsize=(8.4, .55 * len(values) + 1.5)); y = np.arange(len(values))[::-1]; v = np.array(values); m = np.abs(v).max() * 1.35
    ax.barh(y, v, .55, color=[BLUE if k < 0 else ORANGE for k in v]); ax.axvline(0, color=INK, lw=1.2)
    for a, b in zip(y, v): ax.text(b + np.sign(b) * m * .02, a, format(b, fmt).replace("-", "\u2212"), va="center", ha="left" if b > 0 else "right", fontsize=9)
    ax.set(xlim=(-m, m), yticks=y, yticklabels=labels, xlabel=xlabel); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False)
    ax.text(0, 1.03, left, transform=ax.transAxes, ha="left", fontsize=8.8, color=MUTED); ax.text(1, 1.03, right, transform=ax.transAxes, ha="right", fontsize=8.8, color=MUTED); save(fig, name)


def lit_pruning():
    signed_bars("lit-s3pafes-pruning", ["UNSW-NB15", "CICIDS2017", "CICIDS2018", "HIKARI-2021"], [-.0113, .0042, .0059, .0207],
                "MCC of the full model minus MCC without pruning", "pruning hurts", "pruning helps", "+.4f")


def lit_removal():
    signed_bars("lit-avfdr-removal", ["Hyperplane", "LED", "SEA", "RBF", "Waveform"], [-1.30, -.57, -1.07, 2.32, .10],
                "Error with rule removal minus error without, in points", "removal lowers the error", "removal raises the error", "+.2f")


def lit_lucid():
    fig, ax = plt.subplots(figsize=(8.8, 2.9))
    rows = [("A: 12 retrains each", .916, .867), ("B: detection only, 15 retrains each", .921, .895), ("C: 7 retrains against 17", .915, .921)]
    for i, (l, d, p) in enumerate(rows):
        y = 2 - i; ax.plot([d, p], [y, y], color="#bdbdbd", lw=3, zorder=1); ax.scatter([d], [y], s=80, color=BLUE, zorder=3, label="triggered" if i == 0 else None)
        ax.scatter([p], [y], s=80, color=ORANGE, marker="s", zorder=3, label="periodic" if i == 0 else None)
        for v, o in ((d, p), (p, d)): ax.text(v + (.002 if v > o else -.002), y, f"{v:.3f}", va="center", ha="left" if v > o else "right", fontsize=9)
    ax.set(yticks=[2, 1, 0], yticklabels=[r[0] for r in rows], ylim=(-.6, 2.6), xlim=(.85, .94), xlabel="Accuracy (the axis covers 0.85 to 0.94 only)"); ax.tick_params(axis="y", length=0, colors=INK)
    ax.grid(axis="y", visible=False); ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), ncol=2, fontsize=9); save(fig, "lit-lucid-pairs")


def lit_marto():
    fig, ax = plt.subplots(figsize=(8.4, 3.0)); L = ["All components", "No testing", "No agents", "No rule retirement", "No drift module"]; v = [94.2, 91.7, 89.8, 88.6, 88.4]; y = np.arange(5)[::-1]
    ax.axvline(v[0], color=MUTED, lw=1.2, ls=(0, (6, 4))); ax.hlines(y, v, v[0], color="#bdbdbd", lw=3, zorder=1); ax.scatter(v, y, s=80, color=[BLUE] + [ORANGE] * 4, zorder=3)
    for a, b in zip(y, v): ax.text(b - .2 if b < v[0] else b + .2, a, f"{b:.1f}" + (f" (\u2212{v[0] - b:.1f})" if b < v[0] else ""), va="center", ha="right" if b < v[0] else "left", fontsize=9)
    ax.set(yticks=y, yticklabels=L, ylim=(-.6, 4.6), xlim=(86, 96), xlabel="F1 in per cent (the axis covers 86 to 96 only)"); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False); save(fig, "lit-marto")


def grouped_bars(name, cats, series, ylabel, top, fmt="g", stacked=False, width=8.8, colors=(BLUE, ORANGE)):
    """Side-by-side or stacked bars for separate categories; every bar carries its value."""
    fig, ax = plt.subplots(figsize=(width, 3.5)); x = np.arange(len(cats)); w = .8 if stacked else .8 / len(series); base = np.zeros(len(cats))
    if stacked: w = .62
    for i, (label, v) in enumerate(series.items()):
        v = np.array(v, float); xi = x if stacked else x - .4 + w * (i + .5)
        ax.bar(xi, v, w * (1 if stacked else .92), bottom=base if stacked else 0, color=colors[i], edgecolor="white", linewidth=1, label=label)
        for a, b, z in zip(xi, v, base):
            if not stacked: ax.text(a, b + top * .012, format(b, fmt), ha="center", va="bottom", fontsize=8.5)
            elif b: ax.text(a, z + b / 2, format(b, fmt), ha="center", va="center", fontsize=8.5, color="white" if i == 0 else INK)
        base = base + v if stacked else base
    ax.set(xticks=x, xticklabels=cats, ylabel=ylabel, ylim=(0, top)); ax.tick_params(axis="x", length=0, colors=INK); ax.grid(axis="x", visible=False)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), ncol=len(series), fontsize=9); save(fig, name)


def lit_grouped():
    grouped_bars("lit-yang-cost", ["Sudden", "Gradual", "Covertype", "Recurring", "Airlines", "Electricity"],
                 {"better drift detector": [1.73, 4.83, 1.09, 3.50, 1.41, 1.05], "best fixed period": [4.83, 5.13, 1.14, 2.64, 1.38, 1.04]}, "Cost relative to an optimal\nschedule (lower is better)", 6, ".2f")
    grouped_bars("lit-devfnn", ["SEA", "Hyperplane", "Electricity (about)"], {"depth may change": [91.7, 91.57, 70], "depth fixed": [91.1, 55.52, 70]}, "Classification rate in per cent", 100, "g", width=7.6)
    grouped_bars("lit-delany", ["No update", "Add only", "Add, drop\noldest", "Add, drop\nleast accurate"], {"first mailbox": [15.9, 2.3, 2.3, 1.8], "second mailbox": [12.6, 3.2, 3.2, 4.0]}, "Average class error in per cent", 18, ".1f")
    grouped_bars("lit-crispr", ["Recall", "Precision", "F1"], {"CRISPR-AF": [.983, .45, .62], "random forest": [.991, .99, .99]}, "Score", 1.1, "g", width=7.6)
    grouped_bars("lit-utsha", ["NeSy-IDS", "DeepProbLog detector", "Deep network"], {"before the first update": [85, 72, 65], "after five updates (about)": [92, 80, 69]}, "Zero-day attacks detected,\nper cent", 100, "g", width=7.6)
    grouped_bars("lit-wos-screening", ["Drift\nand rules", "Rule\nupkeep", "Neuro-\nsymbolic", "Trigger,\nschedule", "Ablation", "Explanation"], {"records found": [59, 28, 105, 9, 4, 16], "titles screened": [38, 27, 100, 9, 4, 16]}, "Number", 115)
    yp = dict(stacked=True, colors=(BLUE, "#b6d5f8"))
    grouped_bars("lit-closest-qualifiers", ["Young\nand Ji", "DeepSense", "RuleSense", "IDSForge", "DeepWeave", "QuickSign", "MEID"], {"met (Y)": [1, 2, 0, 2, 3, 0, 1], "partly met (P)": [3, 1, 2, 2, 2, 3, 2]}, "Qualifiers, out of 14", 14, "g", **yp)
    grouped_bars("lit-qualifier-columns", ["Flow", "ValR", "Share", "AdNN", "Delay", "Valid", "Fid", "Frozen", "NNref", "BudPer", "KO", "ShTr", "Seeds", "TrT"],
                 {"met (Y)": [12, 4, 7, 3, 5, 0, 0, 3, 2, 0, 0, 0, 1, 0], "partly met (P)": [8, 10, 6, 11, 2, 7, 4, 12, 10, 5, 2, 4, 6, 3]}, "Works, out of 37", 24, "g", width=10, **yp)
    grouped_bars("lit-round3-scores", ["C1 flow", "C2 drift gate", "C3 lifecycle", "C4 comparator", "C5 longitudinal"], {"Yes": [28, 6, 0, 0, 0], "Partial": [20, 10, 34, 20, 38]}, "Entries, out of 73", 60, "g", **yp)


def level_bars(name, labels, values, xlabel, top, fmt="g", ref=None, ref_text="", width=8.4):
    """Horizontal bars, for categories whose names are long."""
    fig, ax = plt.subplots(figsize=(width, .33 * len(values) + 1.1)); y = np.arange(len(values))[::-1]
    ax.barh(y, values, .62, color=BLUE)
    for a, b in zip(y, values): ax.text(b + top * .01, a, format(b, fmt), va="center", fontsize=8.8)
    if ref is not None: ax.axvline(ref, color=INK, lw=1.5, ls=(0, (6, 4))); ax.text(ref, 1.01, ref_text, transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=8.5, color=MUTED)
    ax.set(yticks=y, yticklabels=labels, xlim=(0, top), xlabel=xlabel); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False); save(fig, name)


def lit_levels():
    level_bars("lit-vocabulary", ["Rule layer", "Adding", "Withdrawing", "Reactivating", "Staleness", "Validity", "Fidelity", "Coverage", "By schedule", "By signal"], [5, 5, 5, 5, 5, 5, 2, 5, 3, 4], "Communities with a word for the idea, out of five", 5.4)
    level_bars("lit-corrected-supply", ["SC1, benign without HTTPS", "SC1, HTTPS", "SC3, benign without HTTPS (about)", "SC3, HTTPS (about)", "SC2, benign", "SC4, benign", "GoldenEye, fully answered", "GoldenEye, not fully answered",
                "FTP-Patator", "DoS Hulk", "DDoS"], [1.50, 5.95, 1.29, 5.13, 1.57, 1.30, 1.76, 1.15, 1.99, 4.34, 2.61], "Usable rows divided by the rows most needed", 6.6, ".2f", 1, "exactly enough")
    level_bars("lit-seeds", ["LUCID", "EuroP4 '26", "Kothandaraman", "NischayCSM", "AERCF", "StableGate-IDS", "GF-DT-W", "Fernández-Barrios et al.", "EASA"], [1, 1, 3, 5, 5, 10, 20, 30, 30], "Seeds per experiment, as recorded", 32)


def intro_cases():
    fig, ax = plt.subplots(figsize=(8.8, 3.5)); x = np.arange(5); n, f = [.90, .90, .90, .90, .20], [.90, .925, .475, .90, .56]
    ax.bar(x - .2, n, .37, color=PALE, label="detector's own score"); ax.bar(x + .2, f, .37, color=BLUE, label="fused score")
    for a, b, c in zip(x, n, f): ax.text(a - .2, b + .012, f"{b:.2f}", ha="center", fontsize=8.5); ax.text(a + .2, c - .055, format(c, ".3f" if round(c * 1000) % 10 else ".2f"), ha="center", fontsize=8.5, color="white")
    ax.axhline(.5, color=INK, lw=1.5, ls=(0, (6, 4))); ax.text(4.52, .5, "threshold", va="center", fontsize=8.5, color=MUTED)
    ax.set(xticks=x, xticklabels=["1: no rule\ncovers it", "2: both\nagree", "3: stale rule\noverrules", "4: stale rule\nwithdrawn", "5: rule\nprotects"], ylim=(0, 1.05), xlim=(-.5, 4.5), ylabel="Score (0.5 or more: attack)")
    ax.tick_params(axis="x", length=0, colors=INK); ax.grid(axis="x", visible=False); ax.legend(loc="lower center", bbox_to_anchor=(.5, 1), ncol=2, fontsize=9); save(fig, "five-cases")


# ---- Chapter 5: numbers of the program, from implementation.json (simulations and made-up traffic, no real data)
def implementation():
    D = json.load(open(os.path.join(OUT, "implementation.json"), encoding="utf-8")); S = D["simulations"]
    sd = ["0.04", "0.05", "0.06", "0.08", "0.10"]; x = np.arange(5)
    P = {.03: [.011, .010, .013, .010, .010], 0.: [.98, .91, .88, .84, .64]}
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, m, t, top, f in ((axs[0], .03, "False equivalence (true difference 0.03)", .02, "{:.3f}"), (axs[1], 0., "Power (true difference 0)", 1.15, "{:.2f}")):
        got = [r["equivalent"] for r in S["seed rule"] if r["mean"] == m]
        for i, (v, c, n) in enumerate(((P[m], PALE, "protocol, 12,000 repetitions"), (got, BLUE, "frozen program, 40,000 repetitions"))):
            ax.bar(x + (i - .5) * .4, v, .38, color=c, label=n)
            for a, b in zip(x, v): ax.text(a + (i - .5) * .4, b + top * .012, f.format(b), ha="center", fontsize=8)
        ax.axhline(.01 if m else .8, color=MUTED, lw=1.5, ls=(0, (6, 4))); ax.set(title=t, ylim=(0, top), xlabel="True seed-to-seed SD"); ax.set_xticks(x, sd); ax.grid(axis="x", visible=False)
    h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, fontsize=9, bbox_to_anchor=(.5, -.06)); fig.tight_layout(); save(fig, "impl-seed-rule")

    few = S["few seeds carry the effect"]; share = ["5%", "10%", "20%", "50%"]; x = np.arange(4)
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, key, t, top, f in ((axs[0], "equivalent", "How often equivalence is wrongly claimed", .18, "{:.3f}"), (axs[1], "labelled", "Share of these claims that carry the label", 1.12, "{:.0%}")):
        for i, (s, c) in enumerate(((.01, BLUE), (.04, ORANGE))):
            v = [r[key] for r in few if r["sd"] == s]; ax.bar(x + (i - .5) * .4, v, .38, color=c, label=f"other variation between seeds: SD {s}")
            for a, b in zip(x, v): ax.text(a + (i - .5) * .4, b + top * .012, f.format(b), ha="center", fontsize=8)
        ax.set(title=t, ylim=(0, top), xlabel="Share of seeds that carry the whole difference"); ax.set_xticks(x, share); ax.grid(axis="x", visible=False)
    axs[0].axhline(.01, color=MUTED, lw=1.5, ls=(0, (6, 4))); h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, fontsize=9, bbox_to_anchor=(.5, -.06)); fig.tight_layout(); save(fig, "impl-few-seeds")

    fig, axs = plt.subplots(2, 2, figsize=(10.4, 6), sharex=True, gridspec_kw={"height_ratios": [1.5, 1]})
    for col, (name, t) in enumerate((("SYN-SC1", "New benign service"), ("SYN-SC2", "Changed attack family"))):
        E = D["example"][name]
        for arm, c, w in (("N", INK, 1.6), ("F", ORANGE, 2.2), ("M-drift", BLUE, 2.2)):
            rows = np.array(E[arm], float); mid = (rows[:, 0] + rows[:, 1]) / 2
            axs[0, col].plot(mid, rows[:, 2], color=c, lw=w, marker="o", ms=3.2, label={"N": "N, detector alone", "F": "F, frozen rules", "M-drift": "M-drift, maintained rules"}[arm])
            if arm != "N": axs[1, col].plot(mid, rows[:, 3], color=c, lw=w, marker="o", ms=3.2)
        boundary(axs[0, col], y=1.0); axs[1, col].axvline(B, color=MUTED, lw=1.5, ls=(0, (6, 4)))
        for q in E["completed"]: axs[1, col].axvline(q, color=BLUE, lw=1, alpha=.55, ls=":")
        axs[0, col].set_title(t, pad=18); axs[1, col].set(xlabel="Row of the stream", ylim=(0, 1.05)); kfmt(axs[1, col])
    axs[0, 0].set_ylabel("MCC per window"); axs[1, 0].set_ylabel("Share decided by rules"); h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=9, bbox_to_anchor=(.5, -.04)); fig.tight_layout(); save(fig, "impl-example-run")

    A = D["audit"]; order = [n for n in ("SC1", "SC2", "SC3", "SC4", "EC1", "EC2", "SC5", "SC6", "SC7", "SC1-corrected", "SC2-corrected", "SC3-corrected", "SC4-corrected") if n in A]
    y = np.arange(len(order))[::-1]; fig, axs = plt.subplots(1, 2, figsize=(10.4, 5), sharey=True)
    for i, n in zip(y, order):
        if A[n]["designed"] is None: axs[0].text(.02, i, "no designed change", va="center", fontsize=8.5, color=MUTED); continue
        axs[0].plot([A[n]["unchanged"], A[n]["designed"]], [i, i], color=PALE, lw=3, zorder=1)
        for key, c in (("unchanged", ORANGE), ("designed", BLUE)):
            axs[0].scatter(A[n][key], i, s=46, color=c, zorder=3, label={"unchanged": "traffic that should stay the same (largest)", "designed": "designed change (median)"}[key] if n == "SC1" else None)
            axs[0].text(A[n][key] + .025, i + .18, f"{A[n][key]:.2f}", fontsize=8)
    for k, (key, c, t) in enumerate((("post benign", BLUE, "benign rows"), ("post attack", ORANGE, "attack rows"))):
        v = [A[n]["seen"][key] for n in order]; axs[1].barh(y + (.5 - k) * .38, v, .36, color=c, label=t)
        for i, a in zip(y, v): axs[1].text(a + .01, i + (.5 - k) * .38, f"{a:.0%}", va="center", fontsize=7.5)
    axs[0].set_yticks(y, [n.replace("-", ", ") for n in order]); axs[0].set(xlim=(0, 1.1), xlabel="KS distance", title="Same or changed?"); axs[1].set(xlim=(0, 1.1), xlabel="Share of rows after the boundary", title="Pattern already seen in training")
    for ax in axs: ax.grid(axis="y", visible=False); ax.legend(loc="lower center", bbox_to_anchor=(.5, -.3), fontsize=8.5, ncol=1)
    fig.tight_layout(); save(fig, "impl-audit")

    days = {"": "the scenario itself", "-wed14": "14 February", "-thu15": "15 February", "-fri16": "16 February", "-tue20": "20 February", "-wed21": "21 February", "-wed28": "28 February", "-thu01": "1 March", "-fri02": "2 March"}
    fig, axs = plt.subplots(1, 2, figsize=(10.2, 3.6), sharey=True); y = np.arange(len(days))[::-1]
    for ax, s, t in zip(axs, ("SC6", "SC7"), ("SC6: benign service on port 443 grows", "SC7: password guessing over SSH appears")):
        v = [A[s + d]["designed"] for d in days]; ax.hlines(y, 0, v, color=GRID, lw=2, zorder=1); ax.scatter(v, y, s=60, color=[INK] + [BLUE] * 8, zorder=3)
        for i, a in zip(y, v): ax.text(a + .02, i, f"{a:.2f}", va="center", fontsize=8.5)
        ax.set(title=t, xlim=(0, 1.12), xlabel="KS distance, median over the features"); ax.grid(axis="y", visible=False)
    axs[0].set_yticks(y, days.values(), color=INK); fig.tight_layout(); save(fig, "impl-further-streams")

    names = (("primary", "Core design with the factor modules\nthat share its recording"), ("latency-0", "Label delay 0"), ("latency-10000", "Label delay 10,000"), ("detector-B2", "Second detector (graphics card)"), ("corrected", "Corrected data"), ("further", "Further streams"), ("new", "Other new attacks"), ("forest", "Adaptive random forest"), ("check", "Early check"))
    of = lambda j: [r["wall_seconds"] for k, v in D["times"].items() if k == j or j == "new" and k.startswith("new-") for r in v if not r["scenario"].startswith("SYN-SC5")]
    have = [(n, np.mean(of(j)) / 60) for j, n in names if of(j)]
    level_bars("impl-times", [n for n, _ in have], [m for _, m in have], "Minutes for one run (made-up traffic, full size)", max(m for _, m in have) * 1.15, ".1f", width=9)


def run_hours():
    """Planned: thesis, Table 5.29. Needed: times between the ends of the runs, one after another, 25 and 26 December 2026."""
    rows = (("Second detector (graphics card)", 15.4, 16.2), ("Core design with the factor modules\nthat share its recording", 15.1, 5.4), ("Corrected data", 2.8, 1.4), ("Further streams", 2.6, 1.3),
            ("Other new attacks", 1.4, .8), ("Label delay 0", 1.4, .7), ("Label delay 10,000", 1.3, .6), ("Adaptive random forest", 1.0, .5))
    fig, ax = plt.subplots(figsize=(9, 4.4)); y = np.arange(len(rows))[::-1]
    for k, (c, t) in enumerate(((ORANGE, "planned"), (BLUE, "needed"))):
        v = [r[k + 1] for r in rows]; ax.barh(y + (.5 - k) * .4, v, .36, color=c, label=t)
        for a, b in zip(y, v): ax.text(b + .15, a + (.5 - k) * .4, f"{b:.1f}", va="center", fontsize=8.5)
    ax.set(yticks=y, yticklabels=[r[0] for r in rows], xlim=(0, 18), xlabel="Hours for all runs of the kind, one after another"); ax.tick_params(axis="y", length=0, colors=INK)
    ax.grid(axis="y", visible=False); ax.legend(loc="lower right"); save(fig, "run-hours")


# ---------------------------------------------------------------- Chapter 6: results of the study (results/*.json)
ARM_STYLE = {"N": ("#666666", "-", "detector alone (N)"), "F": (ORANGE, "-", "frozen rules (F)"), "M-drift": (BLUE, "-", "maintained, by signal (M-drift)"), "M-per": (AQUA, (0, (4, 2)), "maintained, on a schedule (M-per)")}
SCN = [f"SC{i}" for i in range(1, 8)]
SHORT = {"SC1": "SC1: new benign, at once", "SC2": "SC2: known attack changes", "SC3": "SC3: new benign, slowly", "SC4": "SC4: new attack", "SC5": "SC5: natural traffic", "SC6": "SC6: new benign, 2018", "SC7": "SC7: new attack, 2018"}


def results(name="results"):
    return json.load(open(os.path.join(OUT, "..", "..", "results", name + ".json"), encoding="utf-8"))


def res_windows():
    W = results("by-window")
    for s in SCN:
        w = W[s]; x = np.array([a for a, _, _ in w["windows"]]); end = w["windows"][-1][1]; first = next(a for a, _, r in w["windows"] if r == "post")
        fig, ax = plt.subplots(figsize=(9.4, 3.6)); step = np.append(x, end)
        for a, (c, ls, lab) in ARM_STYLE.items():
            v = w["arms"][a]["mcc"]; m = lambda k: np.append(v[k], v[k][-1])
            if a in ("N", "F"): ax.fill_between(step, m("p5"), m("p95"), step="post", color=c, alpha=.14, lw=0)
            ax.step(step, m("mean"), where="post", color=c, ls=ls, lw=1.8, label=lab)
        boundary(ax, first); kfmt(ax); ax.set(xlim=(0, end), ylim=(.8, 1.004), xlabel="Row of the stream", ylabel="MCC in the window")
        ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.07), ncol=4, fontsize=8.3, columnspacing=1.2, handlelength=1.8); save(fig, "res-windows-" + s.lower())


def res_hypotheses():
    R = results(); hyp = {"H1": "H1: cost of stale rules", "HR": "HR: gain of maintenance", "H2": "H2: withdrawing minus adding", "H3": "H3: signal minus schedule", "H5": "H5: maintained hybrid minus detector",
                          "H2m": "H2m: withdrawing minus adding", "H3m": "H3m: signal minus schedule"}
    rows = SCN + ["SC2 to SC7", "SC2 to SC5"]; y = np.array([10, 9, 8, 7, 6, 5, 4, 2.4, 1.4])
    for name, hs, lim, unit in (("res-hypotheses-mcc", ["H1", "HR", "H2", "H3", "H5"], (-.075, .108), "Difference in MCC"), ("res-hypotheses-mcsc", ["H2m", "H3m"], (-.7, .35), "Difference in class-balanced correct rule coverage")):
        fig, axs = plt.subplots(1, len(hs), figsize=(2.45 * len(hs) + 1.1, 4.2) if len(hs) > 2 else (8.6, 4.2), sharey=True)
        for ax, h in zip(axs, hs):
            for r, yy in zip(rows, y):
                if r in SCN: e = R["scenarios"][r]["tests"]["hypotheses"][h]; ok = e["status"] == "tested"; c = BLUE if r != "SC1" else "#8bbcf0"
                else:
                    q = R["synthesis"]["primary" if r == "SC2 to SC7" else "without the second dataset"]; e = {**q["directions"], **q["equivalence"]}[h]["pooled"]; ok, c = True, INK
                ax.plot(e["ci95"], [yy] * 2, color=c if ok else "#a9a9a9", lw=2, solid_capstyle="butt")
                ax.plot(e["mean"], yy, "o" if r in SCN else "D", ms=6.5, color=c if ok else "white", mec=c if ok else "#8a8a8a", mew=1.4)
            ax.axvline(0, color=INK, lw=1); m = {"H3": .03, "H3m": .05}.get(h)
            if m: ax.axvspan(-m, m, color="#e9e9e9", zorder=0)
            ax.axhline(3.2, color=PALE, lw=1); ax.set(xlim=lim, ylim=(.7, 10.7), yticks=y, yticklabels=rows); ax.set_title(hyp[h].replace(": ", "\n"), fontsize=9); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False)
            if len(hs) > 2: ax.set_xticks([-.05, 0, .05])
        fig.supxlabel(unit, fontsize=9.5, color=INK, y=-.02); fig.tight_layout(w_pad=1); save(fig, name)


def res_seeds():
    S = results()["scenarios"]; fig, axs = plt.subplots(1, 2, figsize=(9.4, 3.9), sharey=True); g = np.random.default_rng(1)
    for ax, h, t in zip(axs, ("H1", "HR"), ("H1: cost of stale rules, one dot per seed", "HR: gain of maintenance, one dot per seed")):
        for i, s in enumerate(SCN):
            b = S[s]["by_seed"]["arms"]; q = lambda a, r: np.array(b[a]["mcc " + r]); v = (q("N", "post") - q("F", "post")) - (q("N", "pre") - q("F", "pre")) if h == "H1" else q("M-drift", "post") - q("F", "post")
            ax.scatter(v, 6 - i + g.uniform(-.26, .26, len(v)), s=16, color=BLUE, alpha=.55, lw=0); ax.plot([v.mean()] * 2, [6 - i - .36, 6 - i + .36], color=INK, lw=2)
        ax.axvline(0, color=INK, lw=.8); ax.set(yticks=range(7), yticklabels=[SHORT[s] for s in SCN[::-1]], xlim=(-.025, .14), xlabel="Difference in MCC"); ax.set_title(t, fontsize=9.5); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False)
    fig.tight_layout(); save(fig, "res-seeds")


def res_sensitivity():
    Y = results()["synthesis"]; names = ["primary", "without the second dataset", "with SC1"] + [f"without SC{i}" for i in range(2, 8)] + ["with the corrected data", "over the further streams"]
    lab = ["SC2 to SC7 (primary)", "SC2 to SC5", "with SC1 added"] + [f"without SC{i}" for i in range(2, 8)] + ["corrected data for SC2 to SC4", "further streams for SC5 to SC7"]
    fig, axs = plt.subplots(1, 5, figsize=(12.4, 4.3), sharey=True); y = np.arange(len(names))[::-1]
    for ax, h in zip(axs, ("H1", "HR", "H2", "H3", "H5")):
        for n, yy in zip(names, y):
            q = Y[n]; e = (q if h in q else {**q["directions"], **q["equivalence"]})[h].get("pooled")
            if e: ax.plot(e["ci95"], [yy] * 2, color=INK if n == "primary" else BLUE, lw=2); ax.plot(e["mean"], yy, "D", ms=5.5, color=INK if n == "primary" else BLUE)
        if h == "H3": ax.axvspan(-.03, .03, color="#e9e9e9", zorder=0)
        ax.axvline(0, color=INK, lw=1); ax.set(xlim=(-.09, .11), yticks=y, yticklabels=lab, xticks=[-.05, 0, .05, .1]); ax.set_title(h, fontsize=10); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False)
    fig.supxlabel("Pooled difference in MCC, with 95% interval (not adjusted)", fontsize=9.5, color=INK, y=-.02); fig.tight_layout(w_pad=.8); save(fig, "res-sensitivity")


def res_shapley():
    S = results()["scenarios"]; G = (("add", "adding", ORANGE), ("wd", "withdrawing", BLUE), ("re", "reactivating", MAGENTA), ("cr", "refreshing confidence", AQUA))
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.2), sharey=True)
    for ax, m, t in zip(axs, ("mcc", "mcsc"), ("Share of the gain in MCC", "Share of the change in correct rule coverage (MCSC)")):
        for i, s in enumerate(SCN):
            for k, (g, lab, c) in enumerate(G):
                e = S[s]["secondary"]["Shapley values, %s post" % m][g]; yy = 6 - i + .27 - .18 * k
                ax.barh(yy, e["mean"], .16, color=c, label=lab if not i else None); ax.plot(e["ci95"], [yy] * 2, color=INK, lw=.9)
        ax.axvline(0, color=INK, lw=1); ax.set(yticks=range(7), yticklabels=SCN[::-1], xlabel="Shapley value, with 95% interval"); ax.set_title(t, fontsize=9.5); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False)
    h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", bbox_to_anchor=(.5, .98), ncol=4, fontsize=9); fig.tight_layout(); save(fig, "res-shapley")


def res_rule_states():
    W = results("by-window"); K = (("valid", BLUE, "valid"), ("invalid", RED, "invalid"), ("undecided", YELLOW, "undecided"), ("rarely used", PALE, "covers too few rows to say"))
    fig, axs = plt.subplots(2, 7, figsize=(13, 4.1), sharey=True)
    for j, s in enumerate(SCN):
        w = W[s]; x = np.array([a for a, _, _ in w["windows"]]); end = w["windows"][-1][1]; first = next(a for a, _, r in w["windows"] if r == "post")
        for i, a in enumerate(("F", "M-drift")):
            ax = axs[i, j]; base = np.zeros(len(x)); st = w["arms"][a]["rules by state"]; tot = np.array([sum(q.values()) for q in st])
            for k, c, lab in K:
                v = np.array([q[k] for q in st]) / tot; ax.fill_between(np.append(x, end), np.append(base, base[-1]), np.append(base + v, (base + v)[-1]), step="post", color=c, lw=0, label=lab); base += v
            ax.axvline(first, color=INK, lw=1.2, ls=(0, (5, 3))); ax.set(xlim=(0, end), ylim=(0, 1), xticks=[0, first, end]); ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1000:g}k")); ax.grid(visible=False); ax.tick_params(labelsize=7.5)
            for q, al in zip(ax.get_xticklabels(), ("left", "center", "right")): q.set_ha(al)
            if not i: ax.set_title(s, fontsize=10)
            if not j: ax.set_ylabel("frozen (F)" if not i else "maintained\n(M-drift)", fontsize=9); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    h, l = axs[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", bbox_to_anchor=(.5, .98), ncol=4, fontsize=9); fig.supxlabel("Row of the stream (dashed: boundary)", fontsize=9, y=.02); fig.tight_layout(h_pad=.8, w_pad=.5); save(fig, "res-rule-states")


def res_tradeoff():
    S = results()["scenarios"]; fig, axs = plt.subplots(2, 4, figsize=(12, 6), sharex=True, sharey=True); axs = axs.ravel()
    for ax, s in zip(axs, SCN):
        T = S[s]["trade_off"]; k = [a for a in T if a.startswith("K-")]
        ax.scatter([T[a]["coverage"]["mean"] for a in k], [T[a]["mcc"]["mean"] for a in k], s=20, color="#c4c4c4", label="other knockouts", lw=0)
        for a, c, m, lab in (("K-wd", VIOLET, "v", "withdrawing only"), ("K-add", ORANGE, "^", "adding only"), ("M-reb", MAGENTA, "s", "whole layer rebuilt"), ("M-per", AQUA, "D", "maintained, on a schedule"), ("M-drift", BLUE, "o", "maintained, by signal")):
            e = T[a]; g = e["region"]; w, v = np.linalg.eigh(np.array(g["covariance"])); t = np.linspace(0, 2 * np.pi, 120)
            if w.max() > 0:  # the joint 95% bootstrap region of the protocol (8.1): an ellipse
                y, x = np.array(g["centre"])[:, None] + v @ (np.sqrt(np.clip(w, 0, None) * g["radius2"])[:, None] * np.array([np.cos(t), np.sin(t)])); ax.fill(x, y, facecolor=c, alpha=.16, lw=0); ax.plot(x, y, color=c, lw=1)
            ax.scatter(e["coverage"]["mean"], e["mcc"]["mean"], s=38, color=c, marker=m, label=lab, zorder=4, edgecolor="white", lw=.7)
        ax.axhline(0, color=INK, lw=.8); ax.axvline(0, color=INK, lw=.8); ax.axhline(T["N"]["mcc"]["mean"], color="#666666", lw=1.2, ls=(0, (4, 3)), label="detector alone (coverage 0)"); ax.set_title(SHORT[s], fontsize=9.5); ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    axs[0].set(xlim=(-.63, .05), ylim=(-.012, .086)); axs[7].axis("off"); h, l = axs[0].get_legend_handles_labels(); axs[7].legend(h, l, loc="center", fontsize=9)
    for i in (0, 4): axs[i].set_ylabel("Change in MCC\nagainst frozen rules")
    fig.supxlabel("Change in coverage against frozen rules (share of all rows)", fontsize=9.5, y=.01); fig.tight_layout(); save(fig, "res-tradeoff")


def res_coverage():
    W = results("by-window"); fig, axs = plt.subplots(2, 4, figsize=(12, 5.4), sharey=True); axs = axs.ravel()
    for ax, s in zip(axs, SCN):
        w = W[s]; end = w["windows"][-1][1]; step = np.array([a for a, _, _ in w["windows"]] + [end]); first = next(a for a, _, r in w["windows"] if r == "post")
        for a in ("F", "M-drift", "M-per"):
            c, ls, lab = ARM_STYLE[a]; v = w["arms"][a]["coverage"]["mean"]; ax.step(step, np.append(v, v[-1]), where="post", color=c, ls=ls, lw=1.8, label=lab)
        ax.axvline(first, color=MUTED, lw=1.2, ls=(0, (5, 3))); ax.set(xlim=(0, end), ylim=(0, 1.02), xticks=[0, first, end]); ax.set_title(SHORT[s], fontsize=9.5); kfmt(ax); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
        for q, al in zip(ax.get_xticklabels(), ("left", "center", "right")): q.set_ha(al)
    axs[7].axis("off"); h, l = axs[0].get_legend_handles_labels(); axs[7].legend(h, l, loc="center", fontsize=9)
    for i in (0, 4): axs[i].set_ylabel("Rows decided by rules")
    fig.supxlabel("Row of the stream (dashed: boundary)", fontsize=9.5, y=.01); fig.tight_layout(); save(fig, "res-coverage")


def res_factors():
    S = results()["scenarios"]; L = (("detector-B2", "second detector"), ("provenance: P1 without fidelity against P1", "distilled rules, no fidelity test"), ("provenance: P2 against P1 without fidelity", "rules learned from labels"), ("lambda-0.7", "detector weight 0.7"), ("lambda-0.9", "detector weight 0.9"),
                                     ("accept-all", "no validation gate"), ("latency-0", "labels at once"), ("latency-10000", "labels after 10,000 rows"), ("horizon-5000", "evidence of 5,000 rows"), ("horizon-15000", "evidence of 15,000 rows"))
    fig, axs = plt.subplots(1, 7, figsize=(14, 4.4), sharey=True); y = np.arange(len(L) + 1)[::-1]
    for ax, s in zip(axs, SCN):
        e = S[s]["tests"]["hypotheses"]["HR"]; ax.axvspan(*e["ci95"], color="#d6e7fb", zorder=0); ax.plot(e["ci95"], [y[0]] * 2, color=INK, lw=2); ax.plot(e["mean"], y[0], "D", color=INK, ms=5.5)
        for (k, _), yy in zip(L, y[1:]):
            q = S[s]["factors"][k]["mcc"]["M-drift - F, level"]; ax.plot(q["ci95"], [yy] * 2, color=BLUE, lw=2); ax.plot(q["mean"], yy, "o", color=BLUE, ms=5.5)
        ax.axvline(0, color=INK, lw=1); ax.set(xlim=(-.05, .135), yticks=y, yticklabels=["main configuration (40 seeds)"] + [n for _, n in L], xticks=[0, .1]); ax.set_title(s, fontsize=10); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False)
    fig.supxlabel("Gain of maintenance over frozen rules in MCC (M-drift minus F), with 95% interval", fontsize=9.5, y=.0); fig.tight_layout(w_pad=.6); save(fig, "res-factors")


def res_robustness():
    S = results()["scenarios"]; rows = []
    for s in SCN[:4]: q = S[s]["corrected"]["H1"]; rows.append((s + ": corrected data", q["original"], q["corrected"] if "corrected" in q else S[s]["tests on the corrected data"]["hypotheses"]["H1"]))
    for s in SCN[4:]: rows.append((s + ": 8 further streams", S[s]["tests"]["hypotheses"]["H1"], S[s]["tests"]["further"]["hypotheses"]["H1"]))
    pretty = {"ssh-patator": "SSH password guessing", "slowloris": "Slowloris", "slowhttptest": "SlowHTTPTest", "goldeneye": "GoldenEye", "hoic": "DDoS-HOIC", "loic-udp": "DDoS-LOIC-UDP", "botnet": "botnet", "portscan": "port scan"}
    for s in ("SC4", "SC7"):
        for k, v in S[s]["other attacks"].items(): q = v["hypotheses"]["H1"]; rows.append((f"{s}: new attack is {pretty[k]}", q["original"], q["version"]))
    fig, ax = plt.subplots(figsize=(9, 5.8)); y = np.arange(len(rows))[::-1]
    for (n, a, b), yy in zip(rows, y):
        ax.plot(a["ci95"], [yy + .16] * 2, color="#a9a9a9", lw=1.8); ax.plot(a["mean"], yy + .16, "o", ms=5.5, color="#8a8a8a", label="scenario as planned, same seeds" if yy == y[0] else None)
        ax.plot(b["ci95"], [yy - .16] * 2, color=BLUE, lw=1.8); ax.plot(b["mean"], yy - .16, "D", ms=5.5, color=BLUE, label="repeated in the way named on the left" if yy == y[0] else None)
    for k in (8.5, 11.5): ax.axhline(k, color=PALE, lw=1)
    ax.axvline(0, color=INK, lw=1); ax.set(yticks=y, yticklabels=[r[0] for r in rows], xlabel="H1: cost of stale rules in MCC, with 95% interval", ylim=(-.7, len(rows) - .3)); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False); ax.legend(loc="lower center", bbox_to_anchor=(.4, 1), ncol=2, fontsize=9); save(fig, "res-robustness")


def res_arf():
    S = results()["scenarios"]; fig, ax = plt.subplots(figsize=(8.8, 4.3))
    for i, s in enumerate(SCN):
        for k, (a, c, lab) in enumerate((("N", "#666666", "detector alone"), ("F", ORANGE, "frozen rules"), ("M-drift", BLUE, "maintained, by signal"))):
            e = S[s]["forest"][f"{a} - ARF, post"]; yy = 6 - i + .24 - .24 * k; ax.plot(e["ci95"], [yy] * 2, color=c, lw=2); ax.plot(e["mean"], yy, "o", ms=6, color=c, label=lab if not i else None)
    ax.axvline(0, color=INK, lw=1); ax.set(yticks=range(7), yticklabels=[SHORT[s] for s in SCN[::-1]], xlabel="MCC after the change, minus that of the adaptive random forest (10 seeds, 95% interval)"); ax.tick_params(axis="y", length=0, colors=INK); ax.grid(axis="y", visible=False)
    ax.legend(loc="lower center", bbox_to_anchor=(.4, 1), ncol=3, fontsize=9); save(fig, "res-arf")


RESULTS = (res_windows, res_hypotheses, res_seeds, res_sensitivity, res_shapley, res_rule_states, res_tradeoff, res_coverage, res_factors, res_robustness, res_arf)


def disc_last_word():
    X = json.load(open(os.path.join(OUT, "..", "..", "results", "exploratory.json"), encoding="utf-8")); t = np.linspace(.02, .98, 400)
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 4))
    for lam, c, m, dy in ((.5, ORANGE, "0.5", 0), (.7, BLUE, "0.7", 0), (.9, AQUA, "0.9", 0)):
        x = t[t <= lam]; axs[0].plot(x, x / lam, color=c, label=m); axs[0].scatter([lam], [1], color=c, s=44, zorder=5, edgecolor="white", linewidth=1.5, clip_on=False)
        axs[0].plot([lam, 1], [1, 1], color=c, lw=2, ls=(0, (2, 2)), clip_on=False)
    axs[0].text(.03, .97, "dashed: no probability\nis high enough (veto)", ha="left", va="top", fontsize=8.5, color=INK)
    axs[0].set(xlabel="Decision threshold τ", ylabel="Probability the detector needs", xlim=(0, 1), ylim=(0, 1.03)); axs[0].legend(title="Weight of the detector", loc="lower right", fontsize=9, title_fontsize=9)
    axs[0].set_title("To overrule a fully confident benign rule", fontsize=9.5)
    for k, c, mk, n in (("SC4", BLUE, "o", "SC4"), ("SC4-corrected", ORANGE, "D", "SC4, corrected data")):
        z = X[k + ", new attack"]; axs[1].scatter([q["tau"] for q in z], [100 * q["caught late, frozen rules"] for q in z], s=30, color=c, marker=mk, alpha=.75, edgecolor="white", linewidth=.7, label=n, clip_on=False, zorder=4)
    axs[1].axvline(.5, color=MUTED, lw=1.5, ls=(0, (6, 4))); axs[1].set(xlabel="Decision threshold τ of the seed", ylabel="New attack caught late, %", xlim=(0, 1), ylim=(-3, 103)); axs[1].legend(loc="center right", fontsize=9)
    axs[1].set_title("With frozen rules at equal weight, one mark per seed", fontsize=9.5); fig.tight_layout(w_pad=2.5); save(fig, "disc-last-word")


def disc_weight():
    S = results()["scenarios"]; fig, axs = plt.subplots(1, 2, figsize=(9.2, 3.7))
    for sc, c, mk in (("SC2", ORANGE, "D"), ("SC4", BLUE, "o")):
        f = S[sc]["factors"]; h = S[sc]["tests"]["hypotheses"]["H1"]; lv = [f["lambda-0.7"], f["lambda-0.9"]]
        est = [h] + [q["H1"]["level"] for q in lv]; cov = [S[sc]["arms"]["F"]["numbers"]["regions/post/coverage"]] + [q["coverage"]["F, level"] for q in lv]
        dx = -.05 if sc == "SC2" else .05; x = np.arange(3) + dx
        axs[0].errorbar(x, [e["mean"] for e in est], yerr=[[e["mean"] - e["ci95"][0] for e in est], [e["ci95"][1] - e["mean"] for e in est]], color=c, marker=mk, ms=7, lw=2, elinewidth=1.4, capsize=3, label=sc)
        axs[1].plot(x, [100 * e["mean"] for e in cov], color=c, marker=mk, ms=7, label=sc)
    axs[0].axhline(0, color=INK, lw=.8)
    for ax, t, y in zip(axs, ("What stale rules cost", "What the coverage shows"), ("H1, difference in MCC", "Rows decided by frozen rules, %")):
        ax.set(xticks=range(3), xticklabels=["0.5", "0.7", "0.9"], xlabel="Weight of the detector", ylabel=y, xlim=(-.35, 2.35)); ax.set_title(t, fontsize=9.5); ax.grid(axis="x", visible=False)
    axs[1].set_ylim(0, 103); axs[0].legend(loc="upper right"); axs[1].legend(loc="lower right"); fig.tight_layout(w_pad=2.5); save(fig, "disc-weight")


if __name__ == "__main__":
    for f in (fusion_regions, lambda_band, wilson_support, verdict_zones, stream_composition, timing_example, evidence_share, coalitions, shapley_example, tost_power, reestimation_simulation,
              early_check, run_counts, further_streams, equivalence_examples, change_sizes, supply, margin_meaning, scenario_anatomy, sc5_windows, sc5_raw_days,
              lit_pruning, lit_removal, lit_lucid, lit_marto, lit_grouped, lit_levels, intro_cases, implementation, run_hours) + RESULTS + (disc_last_word, disc_weight):
        f()
