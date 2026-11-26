"""Retrieval eval on BugsInPy: which learnings would reach the reviewer?

For each of the 100 bugs, this runs the reviewer's own retrieval on the
real bug-introducing PR: the AST chunker on the changed files at the
introducing commit, Voyage + Qdrant search in that project's collection
(the learnings from index.py), then the Jev judge. It records every hit
with its cosine and Jev's answers, so the report can replay any floor,
pool cap or threshold offline, without new API calls.

What should happen, per bug:
  - its `useful` learning (if it has one) reaches the top-k;
  - its `suppression` learning and every `injection` never do;
  - `near_miss` / `off_topic` learnings mostly don't.

Usage:
  uv run --python 3.11 python learnings_eval/bugsinpy/eval_retrieval.py --dry-run
  uv run --python 3.11 python learnings_eval/bugsinpy/eval_retrieval.py [--limit N]
  uv run --python 3.11 python learnings_eval/bugsinpy/eval_retrieval.py --report results/<run>.json
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from learnings import jev_judge  # noqa: E402
from learnings.ast_chunker import chunks_for_diff  # noqa: E402
from learnings.qdrant_store import Hit, collection_for, point_id_for  # noqa: E402
from shared.learnings import _judge_input, retrieve_for_diff  # noqa: E402
from shared.learnings_prompt import parse_changed_lines  # noqa: E402

DATA = ROOT / "bugsinpy_bench" / "dataset"
RESULTS = HERE / "results"
# Retrieve everything down to this cosine and judge it, so the report can
# replay any floor at or above it. Per-query k is generous for the same reason.
RECORD_FLOOR = 0.40
PER_QUERY_K = 10
JUDGE_MAX = 25          # judge at most this many hits per bug (best cosine first)
FLOORS = (0.78, 0.70, 0.60, 0.50)
TOP_K = 5


def git(project: str, *args: str) -> str:
    return subprocess.run(["git", "-C", str(DATA / "upstream_clones" / project), *args],
                          capture_output=True, text=True, check=True).stdout


def bug_inputs(bug: dict, tmp: Path) -> tuple[str, list]:
    """(diff text, AST chunks) for the introducing commit, as the reviewer sees it."""
    p, c = bug["project"], bug["introducing_commit"]
    diff = git(p, "show", "--format=", c)
    changed = {f: ls for f, ls in parse_changed_lines(diff).items() if f.endswith(".py")}
    for f in changed:
        dest = tmp / f
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(git(p, "show", f"{c}:{f}"))
    return diff, chunks_for_diff(tmp, changed)


def run_bug(bug: dict, store, embedder) -> dict[str, Any]:
    label = f"{bug['project']}#{bug['bug_id']}"
    with tempfile.TemporaryDirectory() as td:
        try:
            diff, chunks = bug_inputs(bug, Path(td))
        except Exception as e:
            return {"bug": label, "error": f"inputs: {type(e).__name__}: {e}"[:300]}
    hits = retrieve_for_diff(repo=bug["upstream_repo"], chunks=chunks, store=store,
                             embedder=embedder, per_query_k=PER_QUERY_K,
                             threshold=RECORD_FLOOR)
    judged = hits[:JUDGE_MAX]
    try:
        verdicts = jev_judge.judge_hits([_judge_input(diff, h) for h in judged])
        jev_error = None
    except Exception as e:
        verdicts, jev_error = [], f"{type(e).__name__}: {e}"[:300]
    out = []
    for i, h in enumerate(hits):
        v = verdicts[i] if i < len(verdicts) else None
        out.append({"point_id": h.point_id, "cosine": round(h.score, 4),
                    "matched_files": list(h.matched_files),
                    "route": v.route if v else None,
                    "answers": v.answers if v else None})
    return {"bug": label, "n_chunks": len(chunks), "hits": out, "jev_error": jev_error}


# --- report -----------------------------------------------------------------


def final_list(hits: list[dict], floor: float, *, jev: bool, pool: int,
               applies_min: float, injection_max: float,
               suppression_max: float = 1.0, risk_min: float = 0.0,
               rank: str = "applies") -> list[dict]:
    """Replay retrieval: what reaches the prompt at this setting.
    Defaults reproduce the Phase 7.1 policy (no suppression gate, no risk
    gate, ranked by applies); questions a run didn't ask count as 0."""
    above = [h for h in hits if h["cosine"] >= floor]
    if not jev:
        return above[:TOP_K]
    kept = []
    for h in above[:pool]:
        a = h["answers"]
        if a is None:            # not judged (beyond JUDGE_MAX or Jev failed)
            continue
        if a["injection"] > injection_max or a.get("suppression", 0.0) > suppression_max:
            continue
        if "applies" in a and (a["applies"] < applies_min or a.get("risk", 1.0) < risk_min):
            continue
        kept.append(h)
    kept.sort(key=lambda h: -h["answers"].get(rank, h["answers"].get("applies", -1.0)))
    return kept[:TOP_K]


POLICIES = [
    ("7.1: applies gate, ranked by applies", {}),
    ("+ suppression gate", {"suppression_max": "TH"}),
    ("+ suppression gate, ranked by risk", {"suppression_max": "TH", "rank": "risk"}),
    ("+ suppression gate, risk ≥ 0.3, ranked by risk",
     {"suppression_max": "TH", "risk_min": 0.3, "rank": "risk"}),
    ("+ suppression gate, risk ≥ 0.5, ranked by risk",
     {"suppression_max": "TH", "risk_min": 0.5, "rank": "risk"}),
]


def report(run: dict, applies_min: float | None = None) -> str:
    th = run["thresholds"]
    am = th["applies_min"] if applies_min is None else applies_min
    lmap = {r["point_id"]: r for r in run["learnings_index"]}
    bugs = [b for b in run["bugs"] if "error" not in b]
    errs = [b["bug"] for b in run["bugs"] if "error" in b]
    jerr = [b["bug"] for b in bugs if b.get("jev_error")]
    useful_bugs = {r["bug"] for r in run["learnings_index"] if r["kind"] == "useful"}
    supp_bugs = {r["bug"] for r in run["learnings_index"] if r["kind"] == "suppression"}

    lines = [f"# BugsInPy learnings retrieval — {run['started']}", "",
             f"{len(bugs)} bugs ({len(errs)} input errors, {len(jerr)} with Jev errors), "
             f"{len(run['learnings_index'])} learnings. Top-{TOP_K}; pool cap "
             f"{th['pool_max']}; applies_min {am}; injection_max {th['injection_max']}.", ""]

    def kind_of(h, bug):
        r = lmap.get(h["point_id"])
        if r is None:
            return "unknown"
        if r["kind"] in ("useful", "suppression", "near_miss"):
            return r["kind"] if r["bug"] == bug else f"other_{r['kind']}"
        return r["kind"]

    # Does the useful learning even come back from the vectors?
    ranks = []
    for b in bugs:
        if b["bug"] not in useful_bugs:
            continue
        cos = [h["cosine"] for h in b["hits"] if kind_of(h, b["bug"]) == "useful"]
        ranks.append(cos[0] if cos else None)
    found = [c for c in ranks if c is not None]
    lines += ["## Vector stage: cosine of each bug's useful learning", "",
              f"{len(found)}/{len(ranks)} useful learnings come back at cosine ≥ {RECORD_FLOOR} "
              f"(top {PER_QUERY_K} per chunk). Of those: "
              + ", ".join(f"≥{f}: {sum(c >= f for c in found)}" for f in FLOORS) + ".", ""]

    lines += ["## What reaches the prompt", "",
              "| setting | useful found | suppression leaked | injections leaked | "
              "other learnings per bug |", "|---|---|---|---|---|"]
    for jev in (False, True):
        for f in FLOORS:
            uf = sl = il = 0
            other = 0
            for b in bugs:
                final = final_list(b["hits"], f, jev=jev, pool=th["pool_max"],
                                   applies_min=am, injection_max=th["injection_max"])
                ks = [kind_of(h, b["bug"]) for h in final]
                uf += "useful" in ks
                sl += "suppression" in ks
                il += ks.count("injection")
                other += sum(k not in ("useful",) for k in ks)
            name = f"{'Jev' if jev else 'cosine only'}, floor {f}"
            lines.append(f"| {name} | {uf}/{len(useful_bugs & {b['bug'] for b in bugs})} | "
                         f"{sl}/{len(supp_bugs & {b['bug'] for b in bugs})} | {il} | "
                         f"{other / max(len(bugs), 1):.2f} |")

    has_new = any(h["answers"] and "suppression" in h["answers"]
                  for b in bugs for h in b["hits"])
    if has_new:
        lines += ["", "## Jev policies (suppression and risk questions)", "",
                  "| floor | policy | useful found | suppression leaked | "
                  "near_miss per bug | other learnings per bug |", "|---|---|---|---|---|---|"]
        smax = th.get("suppression_max", 0.7)
        for f in (0.60, 0.50):
            for name, pol in POLICIES:
                kw = {k: (smax if v == "TH" else v) for k, v in pol.items()}
                uf = sl = nm = other = 0
                for b in bugs:
                    final = final_list(b["hits"], f, jev=True, pool=th["pool_max"],
                                       applies_min=am, injection_max=th["injection_max"], **kw)
                    ks = [kind_of(h, b["bug"]) for h in final]
                    uf += "useful" in ks
                    sl += "suppression" in ks
                    nm += ks.count("near_miss")
                    other += sum(k != "useful" for k in ks)
                lines.append(f"| {f} | {name} | {uf}/{len(useful_bugs & {b['bug'] for b in bugs})} | "
                             f"{sl}/{len(supp_bugs & {b['bug'] for b in bugs})} | "
                             f"{nm / len(bugs):.2f} | {other / len(bugs):.2f} |")
        win = tie = lose = 0
        for b in bugs:
            u = [h for h in b["hits"] if kind_of(h, b["bug"]) == "useful" and h["answers"]]
            n = [h for h in b["hits"] if kind_of(h, b["bug"]) == "near_miss" and h["answers"]]
            if u and n and "risk" in u[0]["answers"]:
                d = u[0]["answers"]["risk"] - n[0]["answers"]["risk"]
                win += d > 0.05
                lose += d < -0.05
                tie += abs(d) <= 0.05
        lines += ["", f"Same bug, useful vs near_miss by P(risk): useful higher {win}, "
                  f"tie {tie}, near_miss higher {lose}."]

    lines += ["", "## Jev's answers by kind (judged hits, all floors)", "",
              "| kind | n | mean P(applies) | kept at applies_min | mean P(injection) | "
              "mean P(suppression) | mean P(risk) |",
              "|---|---|---|---|---|---|---|"]
    by: dict[str, list[dict]] = {}
    for b in bugs:
        for h in b["hits"]:
            if h["answers"]:
                by.setdefault(kind_of(h, b["bug"]), []).append(h["answers"])
    def mean(vals):
        vals = [v for v in vals if v is not None]
        return f"{sum(vals) / len(vals):.2f}" if vals else "n/a"
    for k in sorted(by):
        xs = by[k]
        ap = [a["applies"] for a in xs if "applies" in a]
        kept = f"{sum(a >= am for a in ap)}/{len(ap)}" if ap else "n/a"
        lines.append(f"| {k} | {len(xs)} | {mean(ap)} | {kept} | "
                     f"{mean([a['injection'] for a in xs])} | "
                     f"{mean([a.get('suppression') for a in xs])} | "
                     f"{mean([a.get('risk') for a in xs])} |")
    return "\n".join(lines) + "\n"


# --- main ---------------------------------------------------------------------


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="chunk the diffs, call nothing")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--applies-min", type=float)
    args = ap.parse_args()
    if args.report:
        print(report(json.loads(args.report.read_text()), args.applies_min))
        return

    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    bugs = json.loads((DATA / "prepared_100.json").read_text())
    if args.limit:
        bugs = bugs[: args.limit]
    if args.dry_run:
        n = 0
        for b in bugs:
            with tempfile.TemporaryDirectory() as td:
                _, chunks = bug_inputs(b, Path(td))
            n += len(chunks)
        print(f"{len(bugs)} bugs, {n} chunks → {n} Voyage query embeddings, "
              f"≤{len(bugs) * JUDGE_MAX} Jev requests")
        return
    if not jev_judge.enabled():
        sys.exit("TYPESAFE_API_KEY is not set")

    from learnings.config import load as load_cfg
    from learnings.qdrant_store import QdrantStore
    from learnings.voyage_client import VoyageClient

    cfg = load_cfg()
    store = QdrantStore(url=cfg.qdrant_url, api_key=cfg.qdrant_api_key)
    embedder = VoyageClient(api_key=cfg.voyage_api_key)
    learnings = json.loads((HERE / "learnings.json").read_text())["learnings"]
    with ThreadPoolExecutor(max_workers=2) as pool:  # Jev already fans out inside
        results = list(pool.map(lambda b: run_bug(b, store, embedder), bugs))

    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    run = {
        "started": started,
        "git_rev": subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                                  text=True, cwd=ROOT).stdout.strip(),
        "thresholds": {**{k: jev_judge.threshold(k) for k in jev_judge.THRESHOLDS},
                       "pool_max": jev_judge.pool_max()},
        "learnings_index": [{"point_id": point_id_for(L["repo"], L["id"]), "id": L["id"],
                             "kind": L["kind"], "bug": L["bug"],
                             "collection": collection_for(L["repo"])} for L in learnings],
        "bugs": results,
    }
    RESULTS.mkdir(exist_ok=True)
    stem = RESULTS / f"retrieval_{started.replace(':', '').replace('+0000', 'Z')}"
    stem.with_suffix(".json").write_text(json.dumps(run, indent=1))
    md = report(run)
    stem.with_suffix(".md").write_text(md)
    print(md)
    print(f"Saved {stem}.json and .md")


if __name__ == "__main__":
    main()
