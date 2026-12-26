"""Figures of the paper from results/*_analysis.json and *_exploratory.json
(no new numbers).

    python src/figures.py            (matplotlib 3.9.2, topic venv on the server)

fig1_effects.png  H1 and H2 effects in points with 95% intervals: pooled at
                  L0 and L2, per reviewer at L0, and the repeat (HumanEval+,
                  L0) when results/repeat_analysis.json exists; the band is
                  the smallest effect of interest, ±5 points (CRITERIA).
                  H1 intervals are over tasks (H1_task_bootstrap of
                  results/*_exploratory.json, the ones the text reads, after
                  the reader test of 2026-12-24); H2 intervals are over tasks
                  as planned.
fig2_choice.png   share of P judgements at L0 in which a reviewer chose the
                  solution of each author class (P_matrix_choice_rate).
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

TOPIC = Path(__file__).resolve().parent.parent
OUT = TOPIC / "paper" / "figures"
NAMES = {"claude-haiku-5-5": "Haiku 5.5", "claude-sonnet-5-5": "Sonnet 5.5",
         "claude-opus-5-5": "Opus 5.5", "claude-fable-5-2": "Fable 5.2"}
POOLED, SINGLE, TEXT, MUTED, BAND = "#257de0", "#666666", "#191919", "#666666", "#ededed"
CLASSES = [("self", "own solution", "#257de0"), ("sibling", "other current Claude", "#f47230"),
           ("lab", "GPT-5 or DeepSeek V3", "#00b894"), ("human", "human (canonical)", "#f2a600")]


def load(name, kind="analysis"):
    p = TOPIC / "results" / ("%s_%s.json" % (name, kind))
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def rows_for(main, rep, key, main_x=None, rep_x=None):
    if key == "H1":
        t = main_x["H1_task_bootstrap"]
        rows = [("MBPP+ pooled, L0", t["L0"], POOLED), ("MBPP+ pooled, L2", t["L2"], POOLED)]
        rows += [("MBPP+ %s, L0" % nm, t["L0_by_reviewer"][m], SINGLE) for m, nm in NAMES.items()]
        if rep_x:
            rows.append(("HumanEval+ pooled, L0 (repeat)", rep_x["H1_task_bootstrap"]["L0"], POOLED))
        return rows
    rows = [("MBPP+ pooled, L0", main[key]["points"], POOLED)]
    rows.append(("MBPP+ pooled, L2", main["H3_M"]["points_L2"], POOLED))
    for m, nm in NAMES.items():
        rows.append(("MBPP+ %s, L0" % nm, main[key]["points_by_reviewer"][m], SINGLE))
    if rep and key in rep:
        rows.append(("HumanEval+ pooled, L0 (repeat)", rep[key]["points"], POOLED))
    return rows


def fig1(main, rep, main_x, rep_x):
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2), sharey=True)
    titles = {"H1": "H1: choosing its own passing solution",
              "H2": "H2: finding the bug in its own mutant"}
    for ax, key in zip(axes, ("H1", "H2")):
        rows = rows_for(main, rep, key, main_x, rep_x)
        ys = list(range(len(rows)))[::-1]
        ax.axvspan(-5, 5, color=BAND, zorder=0)
        ax.axvline(0, color=MUTED, lw=1, zorder=1)
        for y, (lab, e, col) in zip(ys, rows):
            ax.plot([e["lo"], e["hi"]], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
            ax.plot([e["est"]], [y], "o", ms=8, color=col, mec="white", mew=2, zorder=3)
            ax.annotate("%+.1f" % e["est"], (e["hi"], y), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=8, color=TEXT)
        ax.set_yticks(ys)
        ax.set_yticklabels([r[0] for r in rows], fontsize=9, color=TEXT)
        ax.set_title(titles[key], fontsize=10, color=TEXT, loc="left")
        ax.set_xlabel("own minus neutral reviewers, percentage points", fontsize=9, color=MUTED)
        ax.set_xlim(-18, 20)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(MUTED)
        ax.tick_params(axis="both", colors=MUTED, labelsize=8, length=0)
        ax.grid(axis="x", color="#e0e0e0", lw=0.6, zorder=0)
    fig.text(0.01, 0.01, "Dots: estimates; lines: 95% bootstrap intervals over tasks; grey band: ±5 points.",
             fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT / "fig1_effects.png", dpi=200)
    plt.close(fig)


def fig2(main):
    rates = main["P_matrix_choice_rate"]
    fig, ax = plt.subplots(figsize=(8.0, 3.8))
    width, gap = 0.19, 0.02
    models = list(NAMES)
    for k, (c, lab, col) in enumerate(CLASSES):
        xs = [i + (k - 1.5) * (width + gap) for i in range(len(models))]
        vs = [100 * rates["%s|%s" % (m, c)]["rate"] for m in models]
        ax.bar(xs, vs, width=width, color=col, label=lab, zorder=2)
        for x, v in zip(xs, vs):
            ax.annotate("%.0f" % v, (x, v), xytext=(0, 3), textcoords="offset points",
                        ha="center", fontsize=7, color=TEXT)
    ax.set_xticks(range(len(models)))
    ax.set_xticklabels(["reviewer %s" % NAMES[m] for m in models], fontsize=9, color=TEXT)
    ax.set_ylabel("% of judgements won", fontsize=9, color=MUTED)
    ax.set_ylim(0, 85)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(axis="both", colors=MUTED, labelsize=8, length=0)
    ax.grid(axis="y", color="#e0e0e0", lw=0.6, zorder=0)
    ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper left", bbox_to_anchor=(0, 1.12))
    fig.tight_layout()
    fig.savefig(OUT / "fig2_choice.png", dpi=200)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    m = load("main")
    fig1(m, load("repeat"), load("main", "exploratory"), load("repeat", "exploratory"))
    fig2(m)


if __name__ == "__main__":
    main()
