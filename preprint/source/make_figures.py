"""Draws the three charts of the preprint as PDF.   Run: python make_figures.py   (needs numpy, matplotlib)

Data: ../../thesis/figures/implementation.json. None of them shows an outcome of the study: they show raw rows
of the streams, a simulation of the seed-number rule, and one run on each of two made-up streams.
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "figures")
D = json.load(open(os.path.join(HERE, "..", "..", "thesis", "figures", "implementation.json"), encoding="utf-8"))
BLUE, ORANGE, INK, MUTED, GRID, PALE = "#257de0", "#f47230", "#191919", "#555555", "#e4e4e4", "#cfcfcf"
plt.rcParams.update({"pdf.fonttype": 42, "font.family": "Arial", "font.size": 7.5, "axes.titlesize": 8, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK, "text.color": INK, "xtick.color": MUTED,
    "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": .6, "axes.axisbelow": True, "legend.frameon": False, "lines.linewidth": 1.6})
DASH = (0, (5, 3))


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight", pad_inches=.02, metadata={"CreationDate": None})
    plt.close(fig)


def streams():
    A = D["audit"]; order = ["SC1", "SC2", "SC3", "SC4", "SC6", "SC7", "SC1-corrected", "SC2-corrected", "SC3-corrected", "SC4-corrected", "SC5"]
    y = np.arange(len(order))[::-1]
    fig, axs = plt.subplots(1, 2, figsize=(6.5, 3.4), sharey=True)
    for i, n in zip(y, order):
        a = A[n]
        if a["designed"] is None: axs[0].text(.02, i, "recorded order: no designed change", va="center", color=MUTED); continue
        axs[0].plot([a["unchanged"], a["designed"]], [i, i], color=PALE, lw=2, zorder=1)
        for k, c, t in (("unchanged", ORANGE, "unchanged traffic, largest over features"), ("designed", BLUE, "designed change, median over features")):
            axs[0].scatter(a[k], i, s=26, color=c, zorder=3, label=t if n == "SC1" else None)
        axs[0].text(a["designed"] + .03, i, f"{a['designed']:.2f}", va="center", fontsize=7)
    for k, (key, c, t) in enumerate((("post benign", BLUE, "benign rows"), ("post attack", ORANGE, "attack rows"))):
        v = [A[n]["seen"][key] for n in order]; axs[1].barh(y + (.5 - k) * .4, v, .34, color=c, label=t)
        for i, b in zip(y, v): axs[1].text(b + .01, i + (.5 - k) * .4, f"{b:.0%}", va="center", fontsize=5.8)
    axs[0].set_yticks(y, [n.replace("-", ", ") for n in order], color=INK)
    axs[0].set(xlim=(0, 1.12), xlabel="Kolmogorov–Smirnov distance", title="(a) What changes, and what does not")
    axs[1].set(xlim=(0, 1.12), xlabel="Share of rows after the boundary", title="(b) Rows that repeat a training row")
    for ax in axs: ax.grid(axis="y", visible=False); ax.legend(loc="upper center", bbox_to_anchor=(.5, -.17), fontsize=7, ncol=1 if ax is axs[0] else 2)
    fig.tight_layout(w_pad=1.5); save(fig, "streams")


def seed_rule():
    S = D["simulations"]; sd = ["0.04", "0.05", "0.06", "0.08", "0.10"]
    fig, axs = plt.subplots(1, 3, figsize=(6.5, 2.05))
    for ax, m, t, top, f in ((axs[0], .03, "(a) False equivalence", .02, "{:.3f}"), (axs[1], 0., "(b) Power", 1.12, "{:.2f}")):
        v = [r["equivalent"] for r in S["seed rule"] if r["mean"] == m]; ax.bar(range(5), v, .62, color=BLUE)
        for a, b in enumerate(v): ax.text(a, b + top * .015, f.format(b), ha="center", fontsize=6.5)
        ax.axhline(.01 if m else .8, color=MUTED, lw=1, ls=DASH); ax.set(ylim=(0, top), xlabel="True seed-to-seed SD", title=t); ax.set_xticks(range(5), sd)
    few = S["few seeds carry the effect"]
    for i, (s, c) in enumerate(((.01, BLUE), (.04, ORANGE))):
        v = [r["equivalent"] for r in few if r["sd"] == s]; axs[2].bar(np.arange(4) + (i - .5) * .42, v, .37, color=c, label=f"other SD {s}")
        for a, b in enumerate(v): axs[2].text(a + (i - .5) * .42, b + .003, f"{b:.2f}", ha="center", fontsize=6)
    axs[2].axhline(.01, color=MUTED, lw=1, ls=DASH); axs[2].set(ylim=(0, .19), xlabel="Seeds that carry the difference", title="(c) False equivalence"); axs[2].set_xticks(range(4), ["5%", "10%", "20%", "50%"])
    axs[2].legend(loc="upper right", fontsize=6.5)
    for ax in axs: ax.grid(axis="x", visible=False)
    fig.tight_layout(w_pad=1.2); save(fig, "seed-rule")


def mechanism():
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 3.5), sharex=True, gridspec_kw={"height_ratios": [1.45, 1]})
    for col, (name, t) in enumerate((("SYN-SC1", "(a) Synthetic: a new benign service"), ("SYN-SC2", "(b) Synthetic: an attack family changes"))):
        E = D["example"][name]
        for arm, c, w, lab in (("N", INK, 1.2, "N: detector alone"), ("F", ORANGE, 1.7, "F: frozen rules"), ("M-drift", BLUE, 1.7, "M-drift: maintained rules")):
            r = np.array(E[arm], float); mid = (r[:, 0] + r[:, 1]) / 2
            axs[0, col].plot(mid, r[:, 2], color=c, lw=w, marker="o", ms=2.3, label=lab)
            if arm != "N": axs[1, col].plot(mid, r[:, 3], color=c, lw=w, marker="o", ms=2.3)
        for ax in axs[:, col]:
            ax.axvline(40_000, color=MUTED, lw=1, ls=DASH)
            for q in E["completed"]: ax.axvline(q, color=BLUE, lw=.9, alpha=.6, ls=":")
        axs[0, col].set_title(t, pad=12); axs[0, col].text(40_000, 1.02, "boundary", transform=axs[0, col].get_xaxis_transform(), ha="center", fontsize=6.5, color=MUTED)
        axs[1, col].set(xlabel="Row of the stream", ylim=(0, 1.05), xlim=(0, 120_000)); axs[1, col].xaxis.set_major_formatter(lambda x, _: f"{x / 1000:.0f}k" if x else "0")
    axs[0, 0].set_ylabel("MCC per window"); axs[1, 0].set_ylabel("Rows decided\nwith rules")
    h, l = axs[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=3, bbox_to_anchor=(.5, -.045))
    fig.tight_layout(); save(fig, "mechanism")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    streams(); seed_rule(); mechanism()
