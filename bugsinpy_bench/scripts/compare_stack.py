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
Writes bugsinpy_bench/results/stack_compare_pilot30.{json,md}.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "bugsinpy_bench" / "results"
ROUTES = ROOT / "bugsinpy_bench" / "routing" / "routes_pilot30.json"

MODELS = ("haiku", "sonnet", "opus")
SWEEPS = {
    "base": {"haiku": "sweep_2026-11-26_haiku55_medium_pilot30",
             "sonnet": "sweep_2026-11-26_sonnet55_high_pilot30",
             "opus": "sweep_2026-11-27_opus55_high_pilot30"},
    "rag": {m: f"sweep_2026-11-27_rag_{m}55_{e}_pilot30"
            for m, e in (("haiku", "medium"), ("sonnet", "high"), ("opus", "high"))},
    "full": {m: f"sweep_2026-11-27_full_{m}55_{e}_pilot30"
             for m, e in (("haiku", "medium"), ("sonnet", "high"), ("opus", "high"))},
}
TIER_MODEL = {"light": "haiku", "standard": "sonnet", "deep": "opus"}
STACK_NAME = {"base": "No learnings (pilot)", "rag": "Learnings (Jev, 0.6)",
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
    args = ap.parse_args()
    roots = {"base": RESULTS, "rag": args.rag_results, "full": RESULTS}
    routes = {r["label"]: r["tier"] for r in json.loads(ROUTES.read_text())["routes"]}
    labels = list(routes)

    data = {s: {m: load_sweep(roots[s] / name) for m, name in by.items()}
            for s, by in SWEEPS.items()}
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
    for s in SWEEPS:
        for m in MODELS:
            setups[f"{s}/all_{m}"] = total(s, lambda lb, m=m: m)
        setups[f"{s}/triage"] = total(s, lambda lb: TIER_MODEL[routes[lb]])

    per_bug = [{"label": lb, "tier": routes[lb],
                **{f"{s}/{m}": data[s][m][lb][0] for s in SWEEPS for m in MODELS}}
               for lb in labels]
    out = {"tier_counts": {t: sum(routes[lb] == t for lb in labels) for t in TIER_MODEL},
           "cost_note": "Review costs only; Jev's own cost is not counted.",
           "setups": setups, "per_bug": per_bug}
    (RESULTS / "stack_compare_pilot30.json").write_text(json.dumps(out, indent=2) + "\n")

    rows = ["| Stack | Haiku 5.5 med | Sonnet 5.5 high | Opus 5.5 high | Jev triage |",
            "|---|---|---|---|---|"]
    for s in SWEEPS:
        cells = [setups[f"{s}/all_{m}"] for m in MODELS] + [setups[f"{s}/triage"]]
        rows.append(f"| {STACK_NAME[s]} | " + " | ".join(
            f"{c['found']}/30 · ${c['cost_usd']:.2f}" for c in cells) + " |")
    md = "\n".join(["# Stack comparison, 30 pilot bugs", "",
                    f"Triage routes: {out['tier_counts']}. {out['cost_note']}", "", *rows, ""])
    (RESULTS / "stack_compare_pilot30.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
