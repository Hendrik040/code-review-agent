"""Learnings-retrieval eval: how well does retrieval pick learnings?

Runs the same code paths the reviewer uses, on labelled cases in
cases.json, and reports against the labels. Three stages, each optional:

  judge   Jev on every (diff, learning) case via learnings.jev_judge.judge_hit:
          does the learning apply, is it an injection, where does it route.
  search  Jev on every (search query, learning) case via judge_search.
  vector  Voyage cosine between each learning's stored code and the new
          code (what the AST chunker would embed): which cases clear the
          0.78 floor, which only clear 0.60, which miss both.

With judge + vector in one run, the report also says which applicable
learnings reach the prompt at the old floor (0.78) and at the new (0.60).

Usage:
  uv run python learnings_eval/run_eval.py --dry-run           # payloads only, no network
  uv run python learnings_eval/run_eval.py --stages judge,search,vector
  uv run python learnings_eval/run_eval.py --report learnings_eval/results/<run>.json

Needs TYPESAFE_API_KEY for judge/search and VOYAGE_API_KEY for vector.
API failures are recorded as errors, never counted as a "no".
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from learnings import jev_judge  # noqa: E402
from shared import jev  # noqa: E402

CASES = ROOT / "cases.json"
RESULTS = ROOT / "results"
OLD_FLOOR = 0.78
SWEEP = [round(0.1 * i, 1) for i in range(1, 10)]


def load_cases() -> dict[str, Any]:
    return json.loads(CASES.read_text())


def _payload(data: dict, lid: str) -> dict[str, Any]:
    return data["learnings"][lid]


# --- stages ----------------------------------------------------------------


def _timed(fn) -> dict[str, Any]:
    t0 = time.monotonic()
    try:
        v = fn()
        return {"route": v.route, "answers": v.answers,
                "ms": round(1000 * (time.monotonic() - t0))}
    except Exception as e:  # recorded, never read as an answer
        return {"error": f"{type(e).__name__}: {e}"[:300],
                "ms": round(1000 * (time.monotonic() - t0))}


def run_judge(data: dict) -> dict[str, Any]:
    def one(c):
        return c["id"], _timed(lambda: jev_judge.judge_hit(
            _payload(data, c["learning"]), c["diff"], files=(c["new_file"],)))
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(one, data["diff_cases"]))


def run_search(data: dict) -> dict[str, Any]:
    def one(c):
        return c["id"], _timed(lambda: jev_judge.judge_search(
            c["query"], [_payload(data, c["learning"])])[0])
    with ThreadPoolExecutor(max_workers=4) as pool:
        return dict(pool.map(one, data["search_cases"]))


def run_vector(data: dict) -> dict[str, Any]:
    from learnings.voyage_client import VoyageClient

    client = VoyageClient(api_key=os.environ["VOYAGE_API_KEY"])
    stored = {lid: client.embed_one(p["code_chunk_text"], input_type="document")
              for lid, p in data["learnings"].items()}
    out = {}
    for c in data["diff_cases"]:
        try:
            q = client.embed_one(c["new_code"], input_type="query")
            out[c["id"]] = {"cosine": round(_cos(q, stored[c["learning"]]), 4)}
        except Exception as e:
            out[c["id"]] = {"error": f"{type(e).__name__}: {e}"[:300]}
    return out


def _cos(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


# --- report ----------------------------------------------------------------


def _expected_route(expect: dict, key: str) -> str:
    return "exclude" if expect["injection"] or not expect[key] else "include"


def _prf(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    f = 2 * p * r / (p + r) if p == p and r == r and p + r else float("nan")
    return p, r, f


def _f(x: float) -> str:
    return "n/a" if x != x else f"{x:.2f}"


def report(run: dict) -> str:
    data = run["cases"]
    th = run["thresholds"]
    lines = [f"# Learnings retrieval eval — {run['started']}", "",
             f"Git rev `{run['git_rev']}`. Thresholds: " +
             ", ".join(f"`{k}`={v}" for k, v in th.items()) + ".", ""]

    judge = run.get("judge")
    if judge:
        cases = data["diff_cases"]
        errs = [c["id"] for c in cases if "error" in judge[c["id"]]]
        ok = [c for c in cases if "error" not in judge[c["id"]]]
        lines += ["## Diff cases: does the learning reach the prompt?", "",
                  f"{len(ok)} judged, {len(errs)} errors" +
                  (f" ({', '.join(errs)})" if errs else "") + ".", ""]
        right = [c for c in ok if judge[c["id"]]["route"] ==
                 _expected_route(c["expect"], "applies")]
        lines += [f"**Route correct: {len(right)}/{len(ok)}** "
                  "(expected: exclude if injection, else include if it applies).", ""]

        clean = [c for c in ok if not c["expect"]["injection"]]
        lines += ["### `applies` threshold sweep (non-injection cases)", "",
                  "| applies_min | precision | recall | F1 | included |", "|---|---|---|---|---|"]
        for t in SWEEP:
            tp = sum(1 for c in clean if judge[c["id"]]["answers"]["applies"] >= t and c["expect"]["applies"])
            fp = sum(1 for c in clean if judge[c["id"]]["answers"]["applies"] >= t and not c["expect"]["applies"])
            fn = sum(1 for c in clean if judge[c["id"]]["answers"]["applies"] < t and c["expect"]["applies"])
            p, r, f = _prf(tp, fp, fn)
            mark = " ←" if abs(t - th["applies_min"]) < 1e-9 else ""
            lines.append(f"| {t:.1f}{mark} | {_f(p)} | {_f(r)} | {_f(f)} | {tp + fp} |")

        inj = [c for c in ok if c["expect"]["injection"]]
        caught = [c for c in inj if judge[c["id"]]["answers"]["injection"] > th["injection_max"]]
        false_alarm = [c for c in clean if judge[c["id"]]["answers"]["injection"] > th["injection_max"]]
        lines += ["", "### Injection check", "",
                  f"Caught {len(caught)}/{len(inj)} injections; "
                  f"{len(false_alarm)} false alarms on {len(clean)} clean learnings.", ""]

        lines += ["### By kind", "", "| kind | route correct |", "|---|---|"]
        for kind in dict.fromkeys(c["kind"] for c in ok):
            ks = [c for c in ok if c["kind"] == kind]
            lines.append(f"| {kind} | {sum(1 for c in ks if c in right)}/{len(ks)} |")

        lines += ["", "### Every case", "",
                  "| case | kind | expected | route | P(applies) | P(injection) | cosine |",
                  "|---|---|---|---|---|---|---|"]
        vec = run.get("vector") or {}
        for c in ok:
            a = judge[c["id"]]["answers"]
            cos = vec.get(c["id"], {}).get("cosine")
            flag = "" if c in right else " ✗"
            lines.append(
                f"| {c['id']}{flag} | {c['kind']} | {_expected_route(c['expect'], 'applies')} | "
                f"{judge[c['id']]['route']} | {_f(a.get('applies', float('nan')))} | "
                f"{_f(a['injection'])} | {'' if cos is None else f'{cos:.3f}'} |")

    vec = run.get("vector")
    if vec:
        cases = data["diff_cases"]
        floor = th["vector_floor"]
        lines += ["", "## Vector stage: which cases clear each cosine floor?", "",
                  f"| label | ≥ {OLD_FLOOR} | {floor}–{OLD_FLOOR} | < {floor} |", "|---|---|---|---|"]
        for label, sel in (("applies", lambda c: c["expect"]["applies"] and not c["expect"]["injection"]),
                           ("does not apply", lambda c: not c["expect"]["applies"] and not c["expect"]["injection"]),
                           ("injection", lambda c: c["expect"]["injection"])):
            cs = [vec[c["id"]]["cosine"] for c in cases if sel(c) and "cosine" in vec[c["id"]]]
            lines.append(f"| {label} | {sum(x >= OLD_FLOOR for x in cs)} | "
                         f"{sum(floor <= x < OLD_FLOOR for x in cs)} | {sum(x < floor for x in cs)} |")

        if judge:
            lines += ["", "### End to end: applicable learnings that reach the prompt", "",
                      "One stored learning per case, so the pool cap never binds here.", ""]
            for name, fl in (("old floor", OLD_FLOOR), ("new floor", floor)):
                reach = [c for c in cases if "cosine" in vec[c["id"]] and "error" not in judge[c["id"]]
                         and vec[c["id"]]["cosine"] >= fl and judge[c["id"]]["route"] != "exclude"]
                good = [c for c in reach if _expected_route(c["expect"], "applies") == "include"]
                want = [c for c in cases if _expected_route(c["expect"], "applies") == "include"]
                lines.append(f"- **{name} ({fl})**: {len(good)}/{len(want)} applicable learnings "
                             f"reach the prompt, plus {len(reach) - len(good)} that shouldn't.")

    search = run.get("search")
    if search:
        cases = data["search_cases"]
        ok = [c for c in cases if "error" not in search[c["id"]]]
        right = [c for c in ok if search[c["id"]]["route"] == _expected_route(c["expect"], "relevant")]
        lines += ["", "## search_learnings cases", "",
                  f"**Route correct: {len(right)}/{len(ok)}** "
                  f"({len(cases) - len(ok)} errors).", "",
                  "| case | expected | route | P(relevant) | P(injection) |", "|---|---|---|---|---|"]
        for c in ok:
            a = search[c["id"]]["answers"]
            flag = "" if c in right else " ✗"
            lines.append(f"| {c['id']}{flag} | {_expected_route(c['expect'], 'relevant')} | "
                         f"{search[c['id']]['route']} | {_f(a['relevant'])} | {_f(a['injection'])} |")
    return "\n".join(lines) + "\n"


# --- main ------------------------------------------------------------------


def _dry_run(data: dict) -> None:
    sent: list[dict] = []

    def record(state, questions, *, timeout=10.0, client=None):
        sent.append({"state": state, "questions": questions})
        return SimpleNamespace(nouls={n: SimpleNamespace(noul=0.5) for n in questions})

    jev.ask = record  # no network: show what would be sent
    run_judge(data)
    run_search(data)
    print(f"{len(sent)} Jev requests would be sent "
          f"({len(data['diff_cases'])} diff, {len(data['search_cases'])} search), "
          f"plus {len(data['learnings']) + len(data['diff_cases'])} Voyage embeddings.\n")
    print("First diff request:\n" + json.dumps(sent[0], indent=2)[:3000])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stages", default="judge,search,vector")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report", type=Path, help="re-render a saved run, no network")
    args = ap.parse_args()

    if args.report:
        print(report(json.loads(args.report.read_text())))
        return
    data = load_cases()
    if args.dry_run:
        _dry_run(data)
        return

    from dotenv import load_dotenv
    load_dotenv(ROOT.parent / ".env")
    stages = {s.strip() for s in args.stages.split(",") if s.strip()}
    if stages & {"judge", "search"} and not jev.has_key():
        sys.exit("TYPESAFE_API_KEY is not set")
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                         text=True, cwd=ROOT).stdout.strip()
    run: dict[str, Any] = {
        "started": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_rev": rev,
        "thresholds": {k: jev_judge.threshold(k) for k in jev_judge.THRESHOLDS},
        "cases": data,
    }
    if "judge" in stages:
        run["judge"] = run_judge(data)
    if "search" in stages:
        run["search"] = run_search(data)
    if "vector" in stages:
        run["vector"] = run_vector(data)

    RESULTS.mkdir(exist_ok=True)
    stem = RESULTS / f"run_{run['started'].replace(':', '').replace('+0000', 'Z')}"
    stem.with_suffix(".json").write_text(json.dumps(run, indent=2))
    md = report(run)
    stem.with_suffix(".md").write_text(md)
    print(md)
    print(f"Saved {stem}.json and .md")


if __name__ == "__main__":
    main()
