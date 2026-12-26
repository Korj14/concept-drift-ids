"""Writes every result table and chart of the paper from ../results/*.json. No number in them is typed by hand.

    python make_tables_and_figures.py     (needs numpy and matplotlib)
"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
load = lambda n: json.load(open(os.path.join(HERE, "..", "results", n + ".json"), encoding="utf-8"))
R, W, X = load("results"), load("by-window"), load("exploratory"); S = R["scenarios"]
SCN = ["SC1", "SC2", "SC3", "SC4", "SC5", "SC6", "SC7"]


def num(v, d=3):
    t = f"{abs(v):.{d}f}"
    return t if float(t) == 0 else ("$-$" if v < 0 else "") + t


def est(e, d=3): return num(e["mean"], d) + r"\,\ci{" + num(e["ci95"][0], d) + "}{" + num(e["ci95"][1], d) + "}"


def write(name, rows):
    open(os.path.join(HERE, "tables", name + ".tex"), "w", encoding="utf-8", newline="\n").write("% written by make_tables_and_figures.py\n" + "\n".join(rows) + "\n")


def table_arms():
    rows = []
    for s in SCN:
        a = lambda arm, k: S[s]["arms"][arm]["numbers"][k]["mean"]
        rows.append(s + (r"$^{\ast}$" if s == "SC1" else "") + " & " + " & ".join([f"{a(x, 'regions/post/mcc'):.4f}" for x in ("N", "F", "M-drift", "M-per")] + [f"{100 * a(x, 'regions/post/coverage'):.1f}" for x in ("F", "M-drift", "M-per")] + [f"{a(x, 'lifecycle/completed'):.1f}" for x in ("M-drift", "M-per")]) + r"\\")
    write("arms", rows)


def table_tests():
    rows = []
    for s in SCN:
        c = []
        for h in ("H1", "HR", "H2", "H3", "H5"):
            e = S[s]["tests"]["hypotheses"][h]
            if e["status"] != "tested": c.append("n.e."); continue
            o = e["outcome"]; sig = o in ("positive", "negative") or o.startswith("equivalent")
            mark = "" if not sig else (r"$^{\dagger}$" if s != "SC1" and S[s]["tests"]["across"][h]["rejected"] else r"$^{\circ}$")
            t = num(e["mean"], 4) + mark; i = r"\ci{" + num(e["ci95"][0], 4) + "}{" + num(e["ci95"][1], 4) + "}"
            c.append(r"\cell{" + (r"\textbf{" + t + "}" if sig else t) + "}{" + i + "}")
        rows.append(s + (r"$^{\ast}$" if s == "SC1" else "") + " & " + " & ".join(c) + r"\\[1pt]")
    p = R["synthesis"]["primary"]; q = {**p["directions"], **p["equivalence"]}
    rows.append(r"\midrule Pooled & " + " & ".join(r"\cell{" + num(q[h]["pooled"]["mean"], 4) + "}{" + r"\ci{" + num(q[h]["pooled"]["ci95"][0], 4) + "}{" + num(q[h]["pooled"]["ci95"][1], 4) + "}}" for h in ("H1", "HR", "H2", "H3", "H5")) + r"\\")
    write("tests", rows)


def table_robust():
    rows = []
    def row(label, n, get):
        c = []
        for s in ("SC2", "SC4"):
            a, b = get(S[s]); c += [est(a) if a else "--", est(b)]
        rows.append(f"{label} & {n} & " + " & ".join(c) + r"\\")
    H = lambda t: (t["H1"], t["HR"])
    fac = lambda k: (lambda s: (s["factors"][k].get("H1", {}).get("level"), s["factors"][k]["mcc"]["M-drift - F, level"]))
    row("Main configuration", 40, lambda s: H(s["tests"]["hypotheses"])); rows.append(r"\midrule")
    row("Corrected data (tests)", 40, lambda s: H(s["tests on the corrected data"]["hypotheses"]))
    row(r"\quad trimmed means", 40, lambda s: tuple(x["trimmed"] for x in H(s["tests on the corrected data"]["hypotheses"])))
    row(r"Detector weight $\lambda=0.7$", 40, fac("lambda-0.7")); row(r"Detector weight $\lambda=0.9$", 40, fac("lambda-0.9"))
    row("FT-Transformer as detector", 10, fac("detector-B2")); row("Rules learned from labels", 10, fac("provenance: P2 against P1 without fidelity"))
    row("New rules accepted untested", 10, fac("accept-all"))
    row("Labels at once", 10, fac("latency-0")); row("Labels after 10,000 rows", 10, fac("latency-10000"))
    row("Rows unlike any training row", 40, lambda s: H(s["secondary"]["the estimands on rows unlike any training row"]))
    row("Own threshold for each arm", 40, lambda s: (None, s["thresholds chosen again"]["0.5"]["M-drift - F"]))
    write("robust", rows)


def table_attacks():
    rows = []; m = lambda z, k: 100 * sum(x[k] for x in z) / len(z)
    names = [("SC2", "", "GoldenEye, changed", None), ("SC4", "", "FTP password guessing", None), ("SC4", "-new-ssh-patator", "SSH password guessing", "ssh-patator"), ("SC4", "-new-slowloris", "Slowloris", "slowloris"), ("SC4", "-new-slowhttptest", "SlowHTTPTest", "slowhttptest"),
             ("SC7", "", "SSH password guessing", None), ("SC7", "-new-goldeneye", "GoldenEye", "goldeneye"), ("SC7", "-new-slowloris", "Slowloris", "slowloris"), ("SC7", "-new-loic-udp", "DDoS-LOIC-UDP", "loic-udp"), ("SC7", "-new-hoic", "DDoS-HOIC", "hoic"), ("SC7", "-new-portscan", "Port scan", "portscan"), ("SC7", "-new-botnet", "Botnet", "botnet")]
    for s, k, n, key in names:
        z = X[s + k + ", new attack"]; h = S[s]["tests"]["hypotheses"]["H1"] if key is None else S[s]["other attacks"][key]["hypotheses"]["H1"]["version"]
        rows.append(f"{s} & {n}{' (planned)' if key is None else ''} & {len(z)} & {m(z, 'benign'):.1f} & {m(z, 'caught late, detector'):.1f} & {m(z, 'caught late, frozen rules'):.1f} & {est(h)}" + r"\\")
    write("attacks", rows)


BLUE, ORANGE, INK, MUTED, GRID, AQUA = "#257de0", "#f47230", "#191919", "#555555", "#e4e4e4", "#12a594"
plt.rcParams.update({"pdf.fonttype": 42, "font.family": "Arial", "font.size": 7.5, "axes.titlesize": 8, "axes.titleweight": "bold", "axes.titlelocation": "left", "axes.edgecolor": "#bdbdbd", "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True, "legend.frameon": False})
STYLE = {"N": (INK, (0, (4, 2)), "N: detector alone"), "F": (ORANGE, "-", "F: frozen rules"), "M-drift": (BLUE, "-", "M-drift: maintained at signals"), "M-per": (AQUA, (0, (1, 1)), "M-per: maintained on a schedule")}


def save(fig, name):
    fig.savefig(os.path.join(HERE, "figures", name + ".pdf"), bbox_inches="tight", pad_inches=.02, metadata={"CreationDate": None}); plt.close(fig)


def fig_windows():
    fig, axs = plt.subplots(2, 2, figsize=(6.5, 3.7), sharex=True)
    for j, (s, t) in enumerate((("SC2", "a known attack changes"), ("SC4", "a new attack appears"))):
        w = W[s]; step = np.array([a for a, _, _ in w["windows"]] + [w["windows"][-1][1]]) / 1000; first = next(a for a, _, r in w["windows"] if r == "post") / 1000
        for i, k in enumerate(("mcc", "coverage")):
            ax = axs[i, j]
            for a, (c, ls, lab) in STYLE.items():
                if k == "coverage" and a == "N": continue
                v = w["arms"][a][k]; g = lambda q: np.append(v[q], v[q][-1])
                if k == "mcc" and a == "F": ax.fill_between(step, g("p5"), g("p95"), step="post", color=c, alpha=.15, lw=0)
                ax.step(step, g("mean") * (100 if k == "coverage" else 1), where="post", color=c, ls=ls, lw=1.5, label=lab)
            ax.axvline(first, color=MUTED, lw=.9, ls=(0, (5, 3))); ax.set(xlim=(0, step[-1]), ylim=(.8, 1.005) if k == "mcc" else (0, 102))
            ax.set_title(f"({'abcd'[2 * i + j]}) {s}, {t}" if i == 0 else f"({'abcd'[2 * i + j]}) {s}, rule coverage")
            if i: ax.set_xlabel("Row of the stream (thousands)")
    axs[0, 0].set_ylabel("MCC per window"); axs[1, 0].set_ylabel("Rows with a rule verdict, %")
    h, l = axs[0, 0].get_legend_handles_labels(); fig.tight_layout(h_pad=1, w_pad=1.4); fig.legend(h, l, loc="upper center", bbox_to_anchor=(.5, 1.05), ncol=4, fontsize=7, columnspacing=1.2, handlelength=2.2); save(fig, "windows")


def fig_seeds():
    fig, axs = plt.subplots(1, 2, figsize=(6.5, 2.5)); g = np.random.default_rng(1)
    for i, s in enumerate(SCN[1:]):
        b = S[s]["by_seed"]["arms"]; q = lambda a, r: np.array(b[a]["mcc " + r]); v = (q("N", "post") - q("F", "post")) - (q("N", "pre") - q("F", "pre"))
        axs[0].scatter(v, 5 - i + g.uniform(-.25, .25, len(v)), s=9, color=BLUE, alpha=.55, lw=0); axs[0].plot([v.mean()] * 2, [4.65 - i, 5.35 - i], color=INK, lw=1.6)
    axs[0].axvline(0, color=INK, lw=.7); axs[0].set(yticks=range(6), yticklabels=SCN[:0:-1], xlabel="Cost of stale rules (H1, MCC)", xlim=(-.025, .14)); axs[0].grid(axis="y", visible=False); axs[0].set_title("(a) One dot per run; line: mean")
    for k, c, mk, n in (("SC4", BLUE, "o", "SC4"), ("SC4-corrected", ORANGE, "D", "SC4, corrected data")):
        z = X[k + ", new attack"]; axs[1].scatter([a["tau"] for a in z], [100 * a["caught late, frozen rules"] for a in z], s=15, color=c, marker=mk, alpha=.75, edgecolor="white", linewidth=.4, label=n, clip_on=False, zorder=4)
    axs[1].axvline(.5, color=MUTED, lw=1, ls=(0, (5, 3))); axs[1].set(xlabel=r"Decision threshold $\tau$ of the run", ylabel="New attack caught late, %", xlim=(0, 1), ylim=(-3, 103)); axs[1].legend(loc="center right", fontsize=7, handletextpad=.2); axs[1].set_title("(b) Exploratory: frozen rules in SC4")
    fig.tight_layout(w_pad=1.5); save(fig, "seeds")


for f in (table_arms, table_tests, table_robust, table_attacks, fig_windows, fig_seeds): f()
print("written")
