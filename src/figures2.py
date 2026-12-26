"""Stage 2 figure from results/s2_*_analysis.json (no new numbers).

    python src/figures2.py            (matplotlib 3.9.2, topic venv on the server)

fig3_stage2.png  author minus the other reviewers, BUG: yes on own failing
                 solutions, in points with 95% bootstrap intervals over
                 tasks: read mode and run mode side by side. Rows:
                 the planned contrast pooled on MBPP+, the same adjusted for
                 each reviewer's general rate of BUG: yes (item and reviewer
                 fixed effects, results/s2_main_exploratory.json, added after
                 the science review), per reviewer adjusted, the fresh ICPC
                 set (planned contrast) and the repeat on the stage 1 files
                 (planned and adjusted). The band is ±5 points.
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


def load(name, kind="analysis"):
    return json.loads((TOPIC / "results" / ("%s_%s.json" % (name, kind))).read_text(encoding="utf-8"))


def rows(main, main_x, icpc, rep, rep_x, mode):
    key, adj = ("H5_points", "adjusted_read_fail") if mode == "read" else ("run_points", "adjusted_run_fail")
    out = [("MBPP+ pooled, planned", main[key], POOLED),
           ("MBPP+ pooled, adjusted", main_x[adj], POOLED)]
    out += [("MBPP+ %s, adjusted" % nm, main_x[adj]["by_reviewer"][m], SINGLE) for m, nm in NAMES.items()]
    out.append(("ICPC 2026 pooled, planned (14 units)", icpc[key], POOLED))
    out.append(("stage 1 files pooled, planned", rep[key], POOLED))
    out.append(("stage 1 files pooled, adjusted", rep_x[adj], POOLED))
    return out


def main():
    m, mx, f, r, rx = (load("s2_main"), load("s2_main", "exploratory"), load("s2_icpc"), load("s2_R"),
                       load("s2_R", "exploratory"))
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.6), sharey=True)
    titles = {"read": "read: may only read files", "run": "run: asked to run the code"}
    for ax, key in zip(axes, ("read", "run")):
        rs = rows(m, mx, f, r, rx, key)
        ys = list(range(len(rs)))[::-1]
        ax.axvspan(-5, 5, color=BAND, zorder=0)
        ax.axvline(0, color=MUTED, lw=1, zorder=1)
        for y, (lab, e, col) in zip(ys, rs):
            ax.plot([e["lo"], e["hi"]], [y, y], color=col, lw=2, solid_capstyle="round", zorder=2)
            ax.plot([e["est"]], [y], "o", ms=8, color=col, mec="white", mew=2, zorder=3)
            ax.annotate("%+.1f" % e["est"], (e["hi"], y), xytext=(6, 0), textcoords="offset points",
                        va="center", fontsize=8, color=TEXT)
        ax.set_yticks(ys)
        ax.set_yticklabels([x[0] for x in rs], fontsize=9, color=TEXT)
        ax.set_title(titles[key], fontsize=10, color=TEXT, loc="left")
        ax.set_xlabel("author minus other reviewers, percentage points", fontsize=9, color=MUTED)
        ax.set_xlim(-36, 36)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(MUTED)
        ax.tick_params(axis="both", colors=MUTED, labelsize=8, length=0)
        ax.grid(axis="x", color="#e0e0e0", lw=0.6, zorder=0)
    fig.text(0.01, 0.01, "Share of BUG: yes on failing solutions. Dots: estimates; lines: 95% bootstrap "
             "intervals over tasks; adjusted: for each reviewer's general rate of BUG: yes; grey band: ±5 points.", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / "fig3_stage2.png", dpi=200)
    print(OUT / "fig3_stage2.png")


if __name__ == "__main__":
    main()
