"""Compare the reviewer with and without learnings and the Jev context
builder, per model and under Jev triage, on the 30 pilot bugs.

Three stacks, each run on Haiku 5.5 medium, Sonnet 5.5 high, Opus 5.5 high:
  base  — no learnings, old context builder (the triage pilot sweeps)
  rag   — learnings with the Jev judge at floor 0.6
  full  — learnings plus the Jev context builder (impact selection)

Triage takes, per bug, the result and cost of the tier the committed Jev
routes (routing/routes_pilot30.json) sent it to: light -> Haiku,
standard -> Sonnet, deep -> Opus. Routing reads only the diff, so the same
routes apply to every stack; Jev's own cost is not counted.

The rag sweeps live in the rag-smoke-test checkout; pass its results dir
with --rag-results. Usage:
  uv run python bugsinpy_bench/scripts/compare_stack.py \
      --rag-results ../rag-smoke-test/bugsinpy_bench/results
--set pilot30 | rest70 | all100 (default pilot30).
Writes bugsinpy_bench/results/stack_compare_<set>.{json,md}.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "bugsinpy_bench" / "results"
ROUTING = ROOT / "bugsinpy_bench" / "routing"
SETS = {"pilot30": ("pilot30",), "rest70": ("rest70",), "all100": ("pilot30", "rest70")}

MODELS = ("haiku", "sonnet", "opus")
EFFORT = {"haiku": "medium", "sonnet": "high", "opus": "high"}
STACKS = ("base", "rag", "full")


def sweep_name(stack: str, model: str, part: str) -> str:
    """Directory name of one sweep. The pilot's base Haiku and Sonnet ran on 11-26."""
    if stack == "base":
        day = "26" if part == "pilot30" and model != "opus" else "27"
        return f"sweep_2026-11-{day}_{model}55_{EFFORT[model]}_{part}"
    return f"sweep_2026-11-27_{stack}_{model}55_{EFFORT[model]}_{part}"
TIER_MODEL = {"light": "haiku", "standard": "sonnet", "deep": "opus"}
STACK_NAME = {"base": "No learnings", "rag": "Learnings (Jev, 0.6)",
              "full": "Learnings + Jev context builder"}


def load_sweep(d: Path) -> dict[str, tuple[bool, float]]:
    """label -> (found by target recall, review cost)."""
    cost = {}
    for line in (d / "suite.md").read_text().splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) > 10 and "#" in c[1] and c[1] != "entry":
            cost[c[1]] = float(c[4].lstrip("$"))
    verdicts = json.loads((d / "judged.json").read_text())["verdicts"]
    hit = {v["label"]: bool(v["target_recall"]) for v in verdicts}
    return {lb: (hit.get(lb, False), cost[lb]) for lb in cost}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rag-results", type=Path, required=True)
    ap.add_argument("--set", choices=sorted(SETS), default="pilot30")
    args = ap.parse_args()
    parts = SETS[args.set]
    roots = {"base": RESULTS, "rag": args.rag_results, "full": RESULTS}
    routes = {r["label"]: r["tier"] for part in parts
              for r in json.loads((ROUTING / f"routes_{part}.json").read_text())["routes"]}
    labels = list(routes)

    data = {}
    for s in STACKS:
        data[s] = {}
        for m in MODELS:
            data[s][m] = {}
            for part in parts:
                data[s][m].update(load_sweep(roots[s] / sweep_name(s, m, part)))
    for s in data:
        for m in MODELS:
            missing = set(labels) - set(data[s][m])
            assert not missing, f"{s}/{m} lacks {sorted(missing)}"

    def total(stack: str, pick) -> dict:
        found = [lb for lb in labels if data[stack][pick(lb)][lb][0]]
        cost = sum(data[stack][pick(lb)][lb][1] for lb in labels)
        return {"found": len(found), "of": len(labels), "cost_usd": round(cost, 4),
                "found_labels": found}

    setups = {}
    for s in STACKS:
        for m in MODELS:
            setups[f"{s}/all_{m}"] = total(s, lambda lb, m=m: m)
        setups[f"{s}/triage"] = total(s, lambda lb: TIER_MODEL[routes[lb]])

    per_bug = [{"label": lb, "tier": routes[lb],
                **{f"{s}/{m}": data[s][m][lb][0] for s in STACKS for m in MODELS}}
               for lb in labels]
    out = {"tier_counts": {t: sum(routes[lb] == t for lb in labels) for t in TIER_MODEL},
           "cost_note": "Review costs only; Jev's own cost is not counted.",
           "set": args.set, "setups": setups, "per_bug": per_bug}
    (RESULTS / f"stack_compare_{args.set}.json").write_text(json.dumps(out, indent=2) + "\n")

    rows = ["| Stack | Haiku 5.5 med | Sonnet 5.5 high | Opus 5.5 high | Jev triage |",
            "|---|---|---|---|---|"]
    for s in STACKS:
        cells = [setups[f"{s}/all_{m}"] for m in MODELS] + [setups[f"{s}/triage"]]
        rows.append(f"| {STACK_NAME[s]} | " + " | ".join(
            f"{c['found']}/{c['of']} · ${c['cost_usd']:.2f}" for c in cells) + " |")
    md = "\n".join([f"# Stack comparison, {args.set} ({len(labels)} bugs)", "",
                    f"Triage routes: {out['tier_counts']}. {out['cost_note']}", "", *rows, ""])
    (RESULTS / f"stack_compare_{args.set}.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
