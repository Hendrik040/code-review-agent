"""Compare Jev questions for filtering linter warnings (offline).

Reads lint_signal.json (warnings on added lines, 100 BugsInPy bugs) and asks
several yes/no questions per warning in one Jev call per bug; questions are
answered independently. Ground truth: POSITIVE marks the warnings that point
at the bug the maintainer fixed (read by hand, see FINDINGS.md); every other
warning counts as noise for this benchmark.

Usage: .venv/bin/python bench_lint/eval_questions.py
Writes bench_lint/eval_questions.json.
"""
from __future__ import annotations

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
from shared import jev, pr_summary  # noqa: E402

WITH_SUMMARY = "--summary" in sys.argv

HERE = Path(__file__).parent
CLONES = ROOT / "bugsinpy_bench/dataset/upstream_clones"

QUESTIONS = {
    # the question lint_signal.py asks today
    "mistake": (
        "Linter warning `warnings.{wid}` was reported on a line that this change added (see `diff`). "
        "Does the warning point to a likely mistake in the change, such as wrong behavior, a crash, or a "
        "name that is unused or undefined because something was forgotten, rather than style or harmless "
        "code, so that a code reviewer should check it?"),
    # is the linter right about this code at all?
    "true_positive": (
        "Is linter warning `warnings.{wid}` factually correct for the code in `diff`, rather than a false "
        "alarm caused by something the linter cannot see, such as attributes set dynamically, names from a "
        "star import, decorators, or code generated at runtime?"),
    # does it touch what the change is about?
    "on_intent": (
        "Does linter warning `warnings.{wid}` concern the behavior that this change adds or modifies (see "
        "`diff`), rather than code the change only moved, renamed, reformatted or left as it was?"),
    # would it break something when run?
    "runtime": (
        "If the condition that linter warning `warnings.{wid}` describes is real, would running this code "
        "produce wrong output, raise an exception, or lose data in a realistic use, rather than only affect "
        "style, readability or maintainability?"),
    # is something unfinished?
    "unfinished": (
        "Does linter warning `warnings.{wid}` suggest that the author of the change left something "
        "unfinished, such as an import, variable or argument added but never used, or a name used but never "
        "defined, that the intended behavior depends on?"),
}

# (label, tool, code, line) of warnings that point at the fixed bug, read by hand.
POSITIVE = {
    ("PySnooper#3", "ruff", "F821"), ("PySnooper#3", "pylint", "E0602"),
    ("thefuck#26", "ruff", "F401"), ("thefuck#26", "pylint", "W0611"),
}
POSITIVE_ZIP = ("keras#3", "ruff", "B905")  # only the zip() over tensors and masks: the top-scored one


def ask(bug: dict) -> dict:
    ws = bug["warnings"]
    if not ws:
        return {}
    p, n = bug["label"].split("#")
    entries = json.loads((ROOT / "bugsinpy_bench/dataset/prepared_pilot30.json").read_text()) + json.loads(
        (ROOT / "bugsinpy_bench/dataset/prepared_rest70.json").read_text())
    e = next(x for x in entries if x["project"] == p and x["bug_id"] == int(n))
    full = subprocess.run(["git", "-C", str(CLONES / p), "diff", "--unified=3", "--no-color",
                           e["introducing_commit"] + "^", e["introducing_commit"]],
                          capture_output=True, text=True).stdout
    diff = full[:24_000]
    state = {"diff": diff}
    if WITH_SUMMARY:
        s = pr_summary.get(full)
        if s:
            state["pr_summary"] = {
                "source": "machine summary written by Haiku from the diff; may be wrong",
                **{k: s[k] for k in ("what_changed", "behavior_before_after", "interfaces_touched",
                                     "data_touched", "error_handling_changes")}}
    state["warnings"] = {w["id"]: {k: w[k] for k in ("tool", "code", "message", "file", "line",
                                                     "line_text")} for w in ws}
    qs = {f"{q}__{w['id']}": {"type": "noul", "instructions": t.format(wid=w["id"])}
          for q, t in QUESTIONS.items() for w in ws}
    resp = jev.ask(state, qs, timeout=60)
    return {k: float(resp.nouls[k].noul) for k in qs if k in resp.nouls}


def main() -> int:
    bugs = [b for b in json.loads((HERE / "lint_signal.json").read_text()) if b["warnings"]]
    with ThreadPoolExecutor(6) as ex:
        answers = list(ex.map(ask, bugs))
    rows = []
    for b, a in zip(bugs, answers):
        zip_ids = sorted((w for w in b["warnings"] if (b["label"], w["tool"], w["code"]) == POSITIVE_ZIP),
                         key=lambda w: -(w["jev"] or 0))[:1]
        for w in b["warnings"]:
            pos = (b["label"], w["tool"], w["code"]) in POSITIVE or w in zip_ids
            rows.append({"label": b["label"], "tool": w["tool"], "code": w["code"], "message": w["message"],
                         "line": w["line"], "positive": pos,
                         **{q: a.get(f"{q}__{w['id']}") for q in QUESTIONS}})
    (HERE / ("eval_questions_summary.json" if WITH_SUMMARY else "eval_questions.json")).write_text(json.dumps(rows, indent=1) + "\n")

    pos = [r for r in rows if r["positive"]]
    print(f"{len(rows)} warnings, {len(pos)} positive ({sorted({r['label'] for r in pos})})")
    def report(name, keep):
        kept = [r for r in rows if keep(r)]
        kp = [r for r in kept if r["positive"]]
        bugs = sorted({r["label"] for r in kp})
        print(f"  {name:38s} kept {len(kept):3d}  positives {len(kp)}/{len(pos)}  bugs {bugs}")
    for q in QUESTIONS:
        for t in (0.5, 0.7):
            report(f"{q} >= {t}", lambda r, q=q, t=t: (r[q] or 0) >= t)
    report("mistake>=.5 and true_positive>=.5", lambda r: r["mistake"] >= .5 and r["true_positive"] >= .5)
    report("mistake>=.5 and on_intent>=.5", lambda r: r["mistake"] >= .5 and r["on_intent"] >= .5)
    report("true_pos>=.5 and (runtime or unfinished)>=.5",
           lambda r: r["true_positive"] >= .5 and max(r["runtime"], r["unfinished"]) >= .5)
    report("mean of all five >= .5", lambda r: sum(r[q] for q in QUESTIONS) / len(QUESTIONS) >= .5)
    print("positives:")
    for r in pos:
        print("   ", r["label"], r["code"], {q: round(r[q], 2) for q in QUESTIONS})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
