"""Builds figures/*.png from results.json."""
import json, os, statistics
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

r = json.load(open("results.json"))
os.makedirs("figures", exist_ok=True)
SIZES = [1000 * 2 ** k for k in range(7)]
COL = {"basic": "#f47230", "improved": "#257de0", "sorted()": "#00b894"}
INK, INK2 = "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e6",
                     "grid.linewidth": 0.8, "legend.frameon": False})
MK = {"basic": "o", "improved": "s", "sorted()": "^"}

# Figure 1 - main experiment, default recursion limit
fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
titles = {"random": "Random", "sorted": "Already sorted", "dups": "Many duplicates (0-9)"}
for ax, kind in zip(axes, ["random", "sorted", "dups"]):
    for algo in ["basic", "improved", "sorted()"]:
        xs, ys, crash = [], [], []
        for n in SIZES:
            st, t = r["main"][f"{algo}|{kind}|{n}"]
            (xs.append(n), ys.append(t * 1000)) if st == "ok" else crash.append(n)
        if xs:
            ax.plot(xs, ys, marker=MK[algo], ms=6, lw=2, color=COL[algo], label=algo)
        if crash:
            ax.plot(crash, [2000] * len(crash), "X", ms=9, color=COL[algo],
                    mec="white", mew=1, label=f"{algo}: RecursionError")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xticks(SIZES); ax.set_xticklabels([f"{n//1000}k" for n in SIZES])
    ax.minorticks_off()
    ax.set_title(titles[kind], color=INK, loc="left")
    ax.set_xlabel("n")
axes[0].set_ylabel("time (ms, log scale)")
h, l = [], []
for ax in axes:
    for hh, ll in zip(*ax.get_legend_handles_labels()):
        if ll not in l: h.append(hh); l.append(ll)
fig.legend(h, l, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.04))
fig.text(0.5, 0.99, "Figure 1. Running time, default recursion limit (X = crashed with RecursionError)",
         ha="center", va="top", color=INK, fontsize=11)
fig.tight_layout(rect=(0, 0.08, 1, 0.94))
fig.savefig("figures/fig1_timing.png", dpi=160, bbox_inches="tight")

# Figure 2 - basic quicksort with recursion limit lifted: quadratic growth
fig, ax = plt.subplots(figsize=(6.4, 4))
for kind, label, col, mk in [("sorted", "basic, sorted input", "#f47230", "o"),
                             ("dups", "basic, duplicates 0-9", "#6a4ce2", "D")]:
    pts = [(n, v[1]) for n in SIZES for v in [r["basic_unlimited"][f"{kind}|{n}"]] if v[0] == "ok"]
    ax.plot(*zip(*pts), marker=mk, ms=6, lw=2, color=col, label=label)
    n0, t0 = pts[0]
    ax.plot(SIZES, [t0 * (n / n0) ** 2 for n in SIZES], ls="--", lw=1, color=col, alpha=0.6)
imp = [(n, r["main"][f"improved|sorted|{n}"][1]) for n in SIZES]
ax.plot(*zip(*imp), marker="s", ms=6, lw=2, color=COL["improved"], label="improved, sorted input")
ax.set_xscale("log"); ax.set_yscale("log"); ax.minorticks_off()
ax.set_xticks(SIZES); ax.set_xticklabels([f"{n//1000}k" for n in SIZES])
ax.set_xlabel("n"); ax.set_ylabel("time (s, log scale)")
ax.set_title("Figure 2. Basic quicksort with the recursion limit lifted\n(dashed = c·n² fitted at n = 1,000)",
             loc="left", color=INK, fontsize=11)
ax.legend()
fig.tight_layout(); fig.savefig("figures/fig2_quadratic.png", dpi=160)

# Figure 3 - cutoff
cs = [1, 4, 8, 16, 32, 64]
med = [r["cutoff"][str(c)]["median"] * 1000 for c in cs]
q = [statistics.quantiles(r["cutoff"][str(c)]["all"], n=4) for c in cs]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
ax.errorbar(range(len(cs)), med, yerr=[[m - qq[0] * 1000 for m, qq in zip(med, q)],
                                       [qq[2] * 1000 - m for m, qq in zip(med, q)]],
            marker="s", ms=7, lw=2, capsize=4, color=COL["improved"], ecolor="#84b9f3")
ax.set_xticks(range(len(cs))); ax.set_xticklabels(cs)
ax.set_xlabel("cutoff"); ax.set_ylabel("time (ms)")
ax.set_title("Figure 3. quicksort_improved, n = 100,000 random\n(median of 15 runs, bars = interquartile range)",
             loc="left", color=INK, fontsize=11)
fig.tight_layout(); fig.savefig("figures/fig3_cutoff.png", dpi=160)
print("ok")
