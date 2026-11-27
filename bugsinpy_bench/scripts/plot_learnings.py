"""Slide charts for the learnings result on all 100 BugsInPy bugs.

1. learnings_cost_vs_found: bugs found over review cost per model and under
   Jev triage, with no learnings, learnings cut at cosine 0.6, and learnings
   judged by Jev. Gray lines join the three runs of one model.
2. learnings_setups_lift: five reviewer setups, each without learnings and
   with Jev-judged learnings. Merged setups count a bug as found when any of
   their reviewers found it, and add up the reviewers' costs; they are
   scored from the stored runs, not run as pipelines.

Usage:
  uv run python bugsinpy_bench/scripts/plot_learnings.py \
      --rag-results ../rag-smoke-test/bugsinpy_bench/results
Writes bugsinpy_bench/results/learnings_{cost_vs_found,setups_lift}.{png,svg}
and learnings_charts.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from compare_stack import MODELS, RESULTS, ROUTING, TIER_MODEL, sweep_name  # noqa: E402
from plot_stack import PARTS, load  # noqa: E402

STACKS = ("base", "cos", "rag")
NAME = {"base": "No learnings", "cos": "Learnings, cosine cutoff 0.6",
        "rag": "Learnings, Jev judge"}
COLOR = {"base": "#2a78d6", "cos": "#eda100", "rag": "#1baf7a"}
MARKER = {"haiku": "o", "sonnet": "s", "opus": "^", "triage": "*"}
SETUP = {"haiku": "Haiku 5.5", "sonnet": "Sonnet 5.5", "opus": "Opus 5.5",
         "triage": "Jev triage"}
INK, MUTED, GRID, LINE = "#1f1f1e", "#6b6a63", "#e6e5e0", "#b4b2a9"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rag-results", type=Path, required=True)
    args = ap.parse_args()
    roots = {"base": RESULTS, "cos": args.rag_results, "rag": args.rag_results}
    routes = {r["label"]: r["tier"] for p in PARTS
              for r in json.loads((ROUTING / f"routes_{p}.json").read_text())["routes"]}
    data = {s: {m: {} for m in MODELS} for s in STACKS}
    for s in STACKS:
        for m in MODELS:
            for p in PARTS:
                data[s][m].update(load(roots[s] / sweep_name(s, m, p)))

    def score(s: str, pick) -> dict:
        """pick(label) -> models reviewing that bug; found if any found it."""
        found = sum(any(data[s][m][lb]["found"] for m in pick(lb)) for lb in routes)
        cost = sum(data[s][m][lb]["cost"] for lb in routes for m in pick(lb))
        return {"found": found, "cost_usd": round(cost, 2)}

    tri = lambda lb: TIER_MODEL[routes[lb]]  # noqa: E731
    single = {s: {**{m: score(s, lambda lb, m=m: [m]) for m in MODELS},
                  "triage": score(s, lambda lb: [tri(lb)])} for s in STACKS}
    merged = {
        "Opus 5.5 alone": lambda lb: ["opus"],
        "Jev triage": lambda lb: [tri(lb)],
        "Triage + Haiku second pass": lambda lb: sorted({tri(lb), "haiku"}),
        "Haiku + Opus on every bug": lambda lb: ["haiku", "opus"],
        "All three on every bug": lambda lb: list(MODELS),
    }
    lift = {n: {s: score(s, f) for s in ("base", "rag")} for n, f in merged.items()}
    (RESULTS / "learnings_charts.json").write_text(
        json.dumps({"single": single, "setups": lift}, indent=2) + "\n")

    plt.rcParams.update({"font.size": 11, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK})

    # Chart 1: bugs found over cost.
    fig, ax = plt.subplots(figsize=(10, 6.2))
    setups = (*MODELS, "triage")
    for k in setups:
        pts = [(single[s][k]["cost_usd"], single[s][k]["found"]) for s in STACKS]
        ax.plot(*zip(*pts), color=LINE, lw=1.3, zorder=1)
    for s in STACKS:
        for k in setups:
            r = single[s][k]
            ax.scatter(r["cost_usd"], r["found"], s=260 if k == "triage" else 110,
                       marker=MARKER[k], color=COLOR[s], edgecolor="white", linewidth=1.8,
                       zorder=3)
            left = k == "triage" or (k == "haiku" and s == "cos")
            dy = {"cos": 7, "rag": -4, "base": -4}[s] if k != "haiku" else (
                {"cos": -12, "rag": 8, "base": -4}[s])
            if k == "haiku" and s == "cos":
                continue  # same 43 as Jev, drawn on top of each other
            text = "43, cosine and Jev" if k == "haiku" and s == "rag" else str(r["found"])
            ax.annotate(text, (r["cost_usd"], r["found"]),
                        xytext=(-11 if left and k == "triage" else 9, dy),
                        textcoords="offset points", ha="right" if k == "triage" else "left",
                        fontsize=10, color=MUTED)
    ax.set_xlim(-0.5, 20.5)
    ax.set_ylim(30, 55)
    ax.set_xticks(range(0, 21, 2))
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:.0f}")
    ax.set_xlabel("Review cost for 100 bugs (USD)")
    ax.set_ylabel("Bugs found (of 100)")
    ax.grid(color=GRID, lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    stack_h = [plt.Line2D([], [], color=COLOR[s], marker="o", lw=0, ms=9, label=NAME[s])
               for s in STACKS]
    setup_h = [plt.Line2D([], [], color=MUTED, marker=MARKER[k], lw=0,
                          ms=13 if k == "triage" else 8, label=SETUP[k]) for k in setups]
    leg = ax.legend(handles=stack_h, loc="upper left", frameon=False)
    ax.add_artist(leg)
    ax.legend(handles=setup_h, loc="lower right", frameon=False)
    ax.set_title("Jev-judged learnings find more bugs than a cosine cutoff, at lower cost",
                 loc="left", fontweight="bold", fontsize=13)
    fig.text(0.01, 0.01, "BugsInPy, 100 bugs, one run per setup. Gray lines join one model's "
             "three runs. Review cost only; Jev's own cost not counted. Judge: Sonnet 4.5.",
             fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    for ext in ("png", "svg"):
        fig.savefig(RESULTS / f"learnings_cost_vs_found.{ext}", dpi=200, facecolor="white")
    plt.close(fig)

    # Chart 2: each setup before and after Jev-judged learnings.
    fig, ax = plt.subplots(figsize=(10, 6.2))
    place = {  # label offsets (points) for the green point's name
        "Opus 5.5 alone": (10, -4, "left"), "Jev triage": (-11, -4, "right"),
        "Triage + Haiku second pass": (-11, 2, "right"),
        "Haiku + Opus on every bug": (-11, 2, "right"),
        "All three on every bug": (-11, 2, "right")}
    for n, v in lift.items():
        a, b = v["base"], v["rag"]
        ax.annotate("", (b["cost_usd"], b["found"]), (a["cost_usd"], a["found"]),
                    arrowprops={"arrowstyle": "-|>", "color": LINE, "lw": 1.4,
                                "shrinkA": 7, "shrinkB": 8}, zorder=1)
        ax.scatter(a["cost_usd"], a["found"], s=110, color=COLOR["base"], edgecolor="white",
                   linewidth=1.8, zorder=3)
        ax.scatter(b["cost_usd"], b["found"], s=110, color=COLOR["rag"], edgecolor="white",
                   linewidth=1.8, zorder=3)
        dx, dy, ha = place[n]
        ax.annotate(f"{n}  {b['found']}", (b["cost_usd"], b["found"]), xytext=(dx, dy),
                    textcoords="offset points", ha=ha, fontsize=10, color=INK)
        ax.annotate(str(a["found"]), (a["cost_usd"], a["found"]), xytext=(9, -12),
                    textcoords="offset points", fontsize=10, color=MUTED)
    ax.set_xlim(10, 26)
    ax.set_ylim(38, 58)
    ax.set_yticks(range(38, 59, 2))
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:.0f}")
    ax.set_xlabel("Review cost for 100 bugs (USD)")
    ax.set_ylabel("Bugs found (of 100)")
    ax.grid(color=GRID, lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(handles=[plt.Line2D([], [], color=COLOR[s], marker="o", lw=0, ms=9,
                                  label=("Jev-judged learnings" if s == "rag" else NAME[s]))
                       for s in ("base", "rag")], loc="lower right", frameon=False)
    ax.set_title("Jev-judged learnings add 6-9 bugs to every setup at about the same cost",
                 loc="left", fontweight="bold", fontsize=13)
    fig.text(0.01, 0.01, "BugsInPy, 100 bugs, one run per reviewer. Merged setups count a bug "
             "when any reviewer found it, scored from stored runs.\nThey also raise more false "
             "alarms, which bugs found does not count.", fontsize=8.5, color=MUTED)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    for ext in ("png", "svg"):
        fig.savefig(RESULTS / f"learnings_setups_lift.{ext}", dpi=200, facecolor="white")
    plt.close(fig)

    for s in STACKS:
        print(s, {k: (v["found"], v["cost_usd"]) for k, v in single[s].items()})
    for n, v in lift.items():
        print(f"{n:28s}", (v["base"]["found"], v["base"]["cost_usd"]),
              "->", (v["rag"]["found"], v["rag"]["cost_usd"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
