"""Figures of the paper, from results/*/analysis.json only.

    python figures.py          -> paper/figures/fig1-stage-a.png, fig2-stage-a2.png, fig3-stage-b.png

Static images: one panel per model, one series per panel, so no legend is needed; each point is
the reuse share of a condition with its 95% bootstrap interval over families.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TOPIC = Path(__file__).resolve().parent.parent
OUT = TOPIC / "paper" / "figures"
BLUE, INK, INK2, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"
MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"]
SHORT = {m: m.split("-")[1] for m in MODELS}

A_ORDER = [("base", "D0, helper in the named file"), ("D1", "D1, sibling module"), ("D2", "D2, deep module"),
           ("N1", "N1, opaque name"), ("S1", "S1, no docstring"), ("Z1", "Z1, large repo, decoys"),
           ("H1", "H1, search first"), ("H2", "H2, map in CLAUDE.md"), ("H3", "H3, named rule"),
           ("H3task", "H3 in task text"), ("T1", "T1, conv task"), ("C", "C, helper named")]
A2_ORDER = [("H0", "H0, no hint"), ("base", "B', D1 with map"), ("H1", "H1, search first"),
            ("H3", "H3, named rule"), ("T1", "T1, conv task"), ("D2", "D2, deep module"),
            ("N1", "N1, opaque name"), ("S1", "S1, no docstring"), ("Z1", "Z1, large repo, decoys")]


def style(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8, length=0)
    ax.set_xlim(-0.03, 1.03)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xticklabels(["0", "", "0.5", "", "1"])
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def panels(res, order, title, path, note):
    fig, axes = plt.subplots(1, len(MODELS), figsize=(9.5, 0.33 * len(order) + 1.3), sharey=True)
    ys = list(range(len(order)))[::-1]
    for ax, m in zip(axes, MODELS):
        style(ax)
        for y, (c, _) in zip(ys, order):
            v = res["reuse"][m].get(c)
            if not v:
                continue
            lo, hi = v["ci95"]
            ax.plot([lo, hi], [y, y], color=BLUE, linewidth=2, solid_capstyle="round")
            ax.plot(v["share"], y, "o", markersize=6, color=BLUE, markeredgecolor="white", markeredgewidth=1)
        ax.set_title(SHORT[m], fontsize=9, color=INK, loc="left")
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([lab for _, lab in order], fontsize=8, color=INK)
    fig.suptitle(title, fontsize=10, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.01, note, fontsize=7.5, color=INK2, ha="left")
    fig.tight_layout(rect=(0, 0.05, 1, 0.97))
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


def stage_b(res, path):
    import itertools
    models = [m for m in MODELS if m in res["reuse"]["D0H0Z0"]]
    fig, axes = plt.subplots(1, 2 * len(models), figsize=(9.5, 2.6), sharey=True)
    for i, (m, z) in enumerate(itertools.product(models, ("Z0", "Z1"))):
        ax = axes[i]
        style(ax)
        ys = [2, 1, 0]
        for y, h in zip(ys, ("H0", "H1", "H2")):
            for k, d in enumerate(("D0", "D1", "D2")):
                v = res["reuse"][f"{d}{h}{z}"][m]
                yy = y + 0.22 * (1 - k)
                lo, hi = v["ci95"]
                ax.plot([lo, hi], [yy, yy], color=BLUE, linewidth=1.5, alpha=0.5)
                ax.plot(v["share"], yy, ["o", "s", "^"][k], markersize=5, color=BLUE, markeredgecolor="white")
        ax.set_title(f"{SHORT[m]}, {'small' if z == 'Z0' else 'large'} repo", fontsize=8.5, color=INK, loc="left")
    axes[0].set_yticks([2, 1, 0])
    axes[0].set_yticklabels(["H0, no hint", "H1, search first", "H2, map"], fontsize=8, color=INK)
    fig.suptitle("Stage B: reuse share by distance, hint and size", fontsize=10, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.01, "Within each hint row: circle D0 (named file), square D1 (sibling), triangle D2 (deep). "
             "Lines are 95% bootstrap intervals over families.", fontsize=7.5, color=INK2, ha="left")
    fig.tight_layout(rect=(0, 0.07, 1, 0.95))
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    note = "Points are reuse shares, lines 95% bootstrap intervals over the 20 families; up to 60 sessions per point."
    a = json.loads((TOPIC / "results" / "a" / "analysis.json").read_text(encoding="utf-8"))
    panels(a, A_ORDER, "Stage A: reuse share by condition, baseline D0", OUT / "fig1-stage-a.png", note)
    a2 = json.loads((TOPIC / "results" / "a2" / "analysis.json").read_text(encoding="utf-8"))
    panels(a2, A2_ORDER, "Stage A': reuse share by condition, baseline D1 with the map", OUT / "fig2-stage-a2.png",
           note)
    b = TOPIC / "results" / "b" / "analysis.json"
    if b.exists():
        stage_b(json.loads(b.read_text(encoding="utf-8")), OUT / "fig3-stage-b.png")


if __name__ == "__main__":
    main()
