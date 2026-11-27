"""Two plots for the stack comparison on all 100 bugs: bugs found over
review cost, and F1, per model and under Jev triage.

F1 uses target recall (bugs whose maintainer fix was found / 100) and
strict precision (findings matching the maintainer bug / all findings),
both from the judge. Usage:
  uv run python bugsinpy_bench/scripts/plot_stack.py \
      --rag-results ../rag-smoke-test/bugsinpy_bench/results
Writes bugsinpy_bench/results/stack_compare_all100.{png,svg} and
stack_metrics_all100.json.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from compare_stack import (  # noqa: E402
    EFFORT, MODELS, RESULTS, ROUTING, TIER_MODEL, sweep_name,
)

PARTS = ("pilot30", "rest70")
# cos: learnings with a plain cosine cutoff (LEARNINGS_FILTER=0,
# LEARNINGS_THRESHOLD=0.6, top-5), no Jev judge; lives with the rag sweeps.
STACKS = ("base", "cos", "rag", "full")
STACK_NAME = {"base": "No learnings", "cos": "Learnings, cosine cutoff 0.6",
              "rag": "Learnings, Jev judge", "full": "Learnings, Jev judge + context builder"}
COLOR = {"base": "#2a78d6", "cos": "#eda100", "rag": "#1baf7a", "full": "#eb6834"}
MARKER = {"haiku": "o", "sonnet": "s", "opus": "^", "triage": "*"}
SETUP_NAME = {"haiku": "Haiku 5.5", "sonnet": "Sonnet 5.5", "opus": "Opus 5.5",
              "triage": "Jev triage"}
INK, MUTED, GRID = "#1f1f1e", "#6b6a63", "#e6e5e0"


def load(d: Path) -> dict[str, dict]:
    """label -> cost, found, findings, matches."""
    cost = {}
    for line in (d / "suite.md").read_text().splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) > 10 and "#" in c[1] and c[1] != "entry":
            cost[c[1]] = float(c[4].lstrip("$"))
    # A run that errored has no verdict; it counts as a miss with no findings,
    # as in compare_stack.py.
    out = {lb: {"cost": c, "found": False, "findings": 0, "matches": 0}
           for lb, c in cost.items()}
    for v in json.loads((d / "judged.json").read_text())["verdicts"]:
        out[v["label"]].update(found=str(v["target_recall"]) == "True",
                               findings=int(v["findings_count"]),
                               matches=int(v["matches_count"]))
    return out


def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    found = sum(r["found"] for r in rows)
    findings = sum(r["findings"] for r in rows)
    matches = sum(r["matches"] for r in rows)
    recall = found / n
    precision = matches / findings if findings else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"found": found, "of": n, "cost_usd": round(sum(r["cost"] for r in rows), 2),
            "recall": round(recall, 4), "precision": round(precision, 4), "f1": round(f1, 4),
            "findings": findings}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rag-results", type=Path, required=True)
    args = ap.parse_args()
    roots = {"base": RESULTS, "cos": args.rag_results, "rag": args.rag_results,
             "full": RESULTS}
    routes = {r["label"]: r["tier"] for p in PARTS
              for r in json.loads((ROUTING / f"routes_{p}.json").read_text())["routes"]}
    data = {s: {m: {} for m in MODELS} for s in STACKS}
    for s in STACKS:
        for m in MODELS:
            for p in PARTS:
                data[s][m].update(load(roots[s] / sweep_name(s, m, p)))
    res = {s: {} for s in STACKS}
    for s in STACKS:
        for m in MODELS:
            res[s][m] = metrics([data[s][m][lb] for lb in routes])
        res[s]["triage"] = metrics([data[s][TIER_MODEL[routes[lb]]][lb] for lb in routes])
    (RESULTS / "stack_metrics_all100.json").write_text(json.dumps(res, indent=2) + "\n")

    plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK})
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.2), gridspec_kw={"width_ratios": [1.1, 1]})
    setups = (*MODELS, "triage")

    # Left: bugs found over cost.
    for s in STACKS:
        pts = [(res[s][k]["cost_usd"], res[s][k]["found"]) for k in MODELS]
        a1.plot(*zip(*pts), color=COLOR[s], lw=1.2, alpha=0.45, zorder=1)
        for k in setups:
            r = res[s][k]
            a1.scatter(r["cost_usd"], r["found"], s=150 if k == "triage" else 70,
                       marker=MARKER[k], color=COLOR[s], edgecolor="white", linewidth=1.5,
                       zorder=3)
            left = k == "triage"
            a1.annotate(str(r["found"]), (r["cost_usd"], r["found"]),
                        xytext=(-9 if left else 7, 6 if s == "cos" else -3),
                        textcoords="offset points",
                        ha="right" if left else "left", fontsize=8, color=MUTED)
    a1.set_xscale("log")
    a1.set_xticks([0.5, 1, 2, 5, 10, 20])
    a1.set_xticklabels(["$0.50", "$1", "$2", "$5", "$10", "$20"])
    a1.set_xlabel("Review cost for 100 bugs (log scale)")
    a1.set_ylabel("Bugs found (of 100)")
    a1.set_title("Bugs found over cost", loc="left", fontweight="bold")
    a1.grid(color=GRID, lw=0.8)
    stack_h = [plt.Line2D([], [], color=COLOR[s], marker="o", lw=0, ms=8, label=STACK_NAME[s])
               for s in STACKS]
    setup_h = [plt.Line2D([], [], color=MUTED, marker=MARKER[k], lw=0,
                          ms=11 if k == "triage" else 7, label=SETUP_NAME[k]) for k in setups]
    leg = a1.legend(handles=stack_h, loc="upper left", frameon=False, fontsize=9)
    a1.add_artist(leg)
    a1.legend(handles=setup_h, loc="lower right", frameon=False, fontsize=9)

    # Right: F1 grouped by setup.
    w = 0.2
    for i, s in enumerate(STACKS):
        xs = [j + (i - 1.5) * w for j in range(len(setups))]
        vals = [res[s][k]["f1"] for k in setups]
        a2.bar(xs, vals, width=w - 0.03, color=COLOR[s], label=STACK_NAME[s], zorder=2)
        for x, v in zip(xs, vals):
            a2.text(x, v + 0.008, f"{v:.2f}", ha="center", fontsize=6.5, color=MUTED)
    a2.set_xticks(range(len(setups)))
    a2.set_xticklabels([SETUP_NAME[k] for k in setups])
    a2.set_ylabel("F1 (target recall × strict precision)")
    a2.set_ylim(0, max(res[s][k]["f1"] for s in STACKS for k in setups) * 1.4)
    a2.set_title("F1", loc="left", fontweight="bold")
    a2.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    a2.legend(frameon=False, fontsize=8.5, loc="upper left", ncol=2)
    for a in (a1, a2):
        a.spines[["top", "right"]].set_visible(False)

    fig.suptitle("BugsInPy, 100 bugs: no learnings vs cosine-filtered vs Jev-judged learnings",
                 x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.text(0.01, 0.005, "Review cost only (Jev cost not counted). Triage routes: "
             "2 Haiku, 26 Sonnet, 72 Opus. Judge: Sonnet 4.5.", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    for ext in ("png", "svg"):
        fig.savefig(RESULTS / f"stack_compare_all100.{ext}", dpi=180, facecolor="white")
    for s in STACKS:
        for k in setups:
            r = res[s][k]
            print(f"{s:5s} {k:7s} found {r['found']:3d}  ${r['cost_usd']:6.2f}  "
                  f"P {r['precision']:.2f}  R {r['recall']:.2f}  F1 {r['f1']:.2f}  "
                  f"findings {r['findings']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
