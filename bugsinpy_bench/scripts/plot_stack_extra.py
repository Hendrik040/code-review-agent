"""Two more views of the 100-bug stack comparison, from the metrics that
plot_stack.py writes (results/stack_metrics_all100.json):

  stack_cost_linear_all100  bugs found over review cost, linear cost axis
  stack_cost_linear_no_rag_all100  the same without the Jev-judge-only stack
  stack_pr_all100           strict precision over target recall, with F1
                            contours

Usage (run plot_stack.py first):
  uv run python bugsinpy_bench/scripts/plot_stack_extra.py
"""
from __future__ import annotations

import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.ticker import MultipleLocator  # noqa: E402

from compare_stack import MODELS, RESULTS  # noqa: E402
from plot_stack import COLOR, GRID, INK, MARKER, MUTED, SETUP_NAME, STACK_NAME, STACKS  # noqa: E402

SETUPS = (*MODELS, "triage")
FOOT = ("Review cost only (Jev cost not counted). Triage routes: 2 Haiku, 26 Sonnet, 72 Opus. "
        "Judge: Sonnet 4.5. Single runs; about ±2 bugs is noise.")


def legends(ax, loc_stack: str, loc_setup: str, stacks=STACKS) -> None:
    stack_h = [plt.Line2D([], [], color=COLOR[s], marker="o", lw=0, ms=8, label=STACK_NAME[s])
               for s in stacks]
    setup_h = [plt.Line2D([], [], color=MUTED, marker=MARKER[k], lw=0,
                          ms=11 if k == "triage" else 7, label=SETUP_NAME[k]) for k in SETUPS]
    ax.add_artist(ax.legend(handles=stack_h, loc=loc_stack, frameon=False, fontsize=9))
    ax.legend(handles=setup_h, loc=loc_setup, frameon=False, fontsize=9)


def style(fig, ax, title: str, out: str) -> None:
    ax.grid(color=GRID, lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(title, x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.text(0.01, 0.01, FOOT, fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    for ext in ("png", "svg"):
        fig.savefig(RESULTS / f"{out}.{ext}", dpi=180, facecolor="white")


def point(ax, s, k, x, y, **kw):
    ax.scatter(x, y, s=170 if k == "triage" else 80, marker=MARKER[k], color=COLOR[s],
               edgecolor="white", linewidth=1.5, zorder=3, **kw)


def cost_plot(res: dict, stacks: tuple, out: str) -> None:
    """Bugs found over cost, linear axis, for the given stacks."""
    fig, ax = plt.subplots(figsize=(11, 6))
    for s in stacks:
        ax.plot([res[s][k]["cost_usd"] for k in MODELS], [res[s][k]["found"] for k in MODELS],
                color=COLOR[s], lw=1.2, alpha=0.4, zorder=1)
        for k in SETUPS:
            r = res[s][k]
            point(ax, s, k, r["cost_usd"], r["found"])
            left = k in ("triage", "haiku") and s in ("rag", "full")
            ax.annotate(str(r["found"]), (r["cost_usd"], r["found"]),
                        xytext=(-9 if left else 8, 6 if s == "cos" else -3),
                        textcoords="offset points", ha="right" if left else "left",
                        fontsize=8.5, color=MUTED)
    ax.set_xlim(-0.5, 20)
    ax.set_ylim(33, 53)
    ax.xaxis.set_major_locator(MultipleLocator(2))
    ax.yaxis.set_major_locator(MultipleLocator(2))
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:.0f}")
    ax.set_xlabel("Review cost for 100 bugs (USD)")
    ax.set_ylabel("Bugs found (of 100)")
    legends(ax, "upper left", "lower right", stacks)
    style(fig, ax, "BugsInPy, 100 bugs: bugs found over cost", out)


def main() -> int:
    res = json.loads((RESULTS / "stack_metrics_all100.json").read_text())
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK})

    # 1. Bugs found over cost, linear axis: all stacks, then without the
    # Jev-judge-only stack.
    cost_plot(res, STACKS, "stack_cost_linear_all100")
    cost_plot(res, ("base", "cos", "full"), "stack_cost_linear_no_rag_all100")

    # 2. Precision over recall, with F1 contours.
    fig, ax = plt.subplots(figsize=(11, 6.5))
    xs = np.linspace(0.3, 0.56, 300)
    ys = np.linspace(0.3, 0.75, 300)
    X, Y = np.meshgrid(xs, ys)
    F = 2 * X * Y / (X + Y)
    cs = ax.contour(X, Y, F, levels=[0.40, 0.42, 0.44, 0.46, 0.48, 0.50, 0.52],
                    colors=GRID, linewidths=1, zorder=0)
    ax.clabel(cs, fmt=lambda v: f"F1 {v:.2f}", fontsize=8, colors=MUTED)
    for s in STACKS:
        for k in SETUPS:
            r = res[s][k]
            point(ax, s, k, r["recall"], r["precision"])
    ax.set_xlim(0.32, 0.54)
    ax.set_ylim(min(res[s][k]["precision"] for s in STACKS for k in SETUPS) - 0.04,
                max(res[s][k]["precision"] for s in STACKS for k in SETUPS) + 0.04)
    ax.xaxis.set_major_locator(MultipleLocator(0.02))
    ax.yaxis.set_major_locator(MultipleLocator(0.02))
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.set_xlabel("Recall: bugs found (of 100)")
    ax.set_ylabel("Precision: findings that match the real bug")
    legends(ax, "upper right", "lower left")
    style(fig, ax, "BugsInPy, 100 bugs: precision over recall (gray curves: equal F1)",
          "stack_pr_all100")
    for s in STACKS:
        for k in SETUPS:
            r = res[s][k]
            print(f"{s:5s} {k:7s} R {r['recall']:.2f} P {r['precision']:.2f} F1 {r['f1']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
