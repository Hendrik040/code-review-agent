"""Offline check: would linter warnings, filtered by Jev, point reviewers at the bug?

For each BugsInPy bug (pilot30 + rest70): check out the reviewed commit
(the introducing commit), run ruff and pylint (bug-type rules only, no
style) on the changed Python files, keep warnings on lines the change
added, then ask Jev one yes/no question per warning: does it point to a
likely mistake a reviewer should check? Each warning is scored against the
maintainer's fix (oracle lines at buggy_commit):

  line hit      same file, within 2 lines of a fixed line, and the file did
                not change between the reviewed commit and buggy_commit
  function hit  same file and same enclosing function as a fixed line

No reviewer runs; the cost is Jev calls only.

Usage: .venv/bin/python bench_lint/lint_signal.py [--limit N] [--only LABEL ...]
Writes bench_lint/lint_signal.json and prints a summary.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
from shared import jev  # noqa: E402

CLONES = ROOT / "bugsinpy_bench/dataset/upstream_clones"
VENV = ROOT / ".venv/bin"
OUT = Path(__file__).parent / "lint_signal.json"

# Bug-type rules only. ruff: pyflakes, bugbear, syntax errors, pylint errors
# and warnings. pylint: errors (minus import resolution, which fails without
# the project's dependencies installed) and a few likely-bug warnings.
RUFF_SELECT = "F,B,E9,PLE,PLW"
PYLINT_ENABLE = ("E,W0101,W0102,W0104,W0106,W0120,W0143,W0199,W0612,W0611,"
                 "W0621,W0631,W0640,W1114")
PYLINT_DISABLE = "E0401,E0611,E0001,E0402"

QUESTION = (
    "Linter warning `warnings.{wid}` was reported on a line that this change "
    "added (see `diff`). Does the warning point to a likely mistake in the "
    "change, such as wrong behavior, a crash, or a name that is unused or "
    "undefined because something was forgotten, rather than style or harmless "
    "code, so that a code reviewer should check it?"
)
MAX_DIFF = 24_000
JEV_TIMEOUT = 20.0


def git(repo: Path, *args: str, check: bool = False) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=check).stdout


def enclosing(source: str, line: int) -> str:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return ""
    best, span = "", None

    def walk(node, prefix):
        nonlocal best, span
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = f"{prefix}{ch.name}"
                end = getattr(ch, "end_lineno", ch.lineno)
                if ch.lineno <= line <= end and (span is None or end - ch.lineno < span):
                    best, span = name, end - ch.lineno
                walk(ch, name + ".")
            else:
                walk(ch, prefix)
    walk(tree, "")
    return best


def added_lines(repo: Path, base: str, head: str) -> dict[str, set[int]]:
    out: dict[str, set[int]] = {}
    cur = None
    for line in git(repo, "diff", "--unified=0", "--no-color", base, head).splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") and line.endswith(".py") else None
            if cur:
                out.setdefault(cur, set())
            continue
        m = re.match(r"@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", line)
        if m and cur:
            start, n = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
            out[cur].update(range(start, start + n))
    return {f: ls for f, ls in out.items() if ls}


def run_ruff(wt: Path, files: list[str]) -> list[dict]:
    r = subprocess.run([str(VENV / "ruff"), "check", "--no-cache", "--isolated", "--select", RUFF_SELECT,
                        "--output-format", "json", "--exit-zero", *files], cwd=wt, capture_output=True, text=True,
                       timeout=120)
    try:
        items = json.loads(r.stdout or "[]")
    except ValueError:
        return []
    return [{"tool": "ruff", "code": i["code"] or "E999", "message": i["message"],
             "file": str(Path(i["filename"]).resolve().relative_to(wt.resolve())), "line": i["location"]["row"]}
            for i in items]


def run_pylint(wt: Path, files: list[str]) -> list[dict]:
    try:
        r = subprocess.run([str(VENV / "pylint"), "--disable=all", f"--enable={PYLINT_ENABLE}",
                            f"--disable={PYLINT_DISABLE}", "--output-format=json", "--score=n",
                            "--persistent=n", *files], cwd=wt, capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired:
        return []
    try:
        items = json.loads(r.stdout or "[]")
    except ValueError:
        return []
    return [{"tool": "pylint", "code": i["message-id"], "message": f"{i['symbol']}: {i['message']}",
             "file": i["path"], "line": i["line"]} for i in items]


def score_with_jev(diff: str, warnings: list[dict]) -> tuple[dict[str, float], str]:
    if not warnings:
        return {}, ""
    state = {"diff": diff[:MAX_DIFF],
             "warnings": {w["id"]: {k: w[k] for k in ("tool", "code", "message", "file", "line", "line_text")}
                          for w in warnings}}
    qs = {w["id"]: {"type": "noul", "instructions": QUESTION.format(wid=w["id"])} for w in warnings}
    try:
        resp = jev.ask(state, qs, timeout=JEV_TIMEOUT)
        return {k: float(resp.nouls[k].noul) for k in qs if k in resp.nouls}, ""
    except Exception as e:  # noqa: BLE001
        return {}, f"{type(e).__name__}: {e}"


def analyze(e: dict) -> dict:
    label = f"{e['project']}#{e['bug_id']}"
    repo = CLONES / e["project"]
    intro, buggy = e["introducing_commit"], e["buggy_commit"]
    oracle = e["oracle"] if isinstance(e["oracle"], list) else ast.literal_eval(e["oracle"])
    added = added_lines(repo, intro + "^", intro)
    files = sorted(added)
    res: dict = {"label": label, "changed_py_files": files, "warnings": []}
    if not files:
        return res
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="lint-") as tmp:
        wt = Path(tmp) / "wt"
        subprocess.run(["git", "-C", str(repo), "worktree", "add", "-q", "--detach", str(wt), intro],
                       capture_output=True, check=True)
        try:
            present = [f for f in files if (wt / f).exists()]
            raw = run_ruff(wt, present) + run_pylint(wt, present)
            sources = {f: (wt / f).read_text(errors="ignore") for f in present}
        finally:
            subprocess.run(["git", "-C", str(repo), "worktree", "remove", "--force", str(wt)], capture_output=True)
    res["lint_s"] = round(time.monotonic() - t0, 1)
    res["raw_warnings"] = len(raw)
    seen = set()
    kept = []
    for w in raw:
        if w["file"] not in added or w["line"] not in added[w["file"]]:
            continue
        key = (w["tool"], w["code"], w["file"], w["line"])
        if key in seen:
            continue
        seen.add(key)
        lines = sources[w["file"]].splitlines()
        w["line_text"] = lines[w["line"] - 1].strip()[:200] if 0 < w["line"] <= len(lines) else ""
        w["function"] = enclosing(sources[w["file"]], w["line"])
        w["id"] = f"w{len(kept)}"
        kept.append(w)
    # oracle: fixed lines at buggy_commit and their enclosing functions
    fixes = []
    for o in oracle:
        src = git(repo, "show", f"{buggy}:{o['file']}")
        same = git(repo, "diff", "--quiet", intro, buggy, "--", o["file"]) == "" and subprocess.run(
            ["git", "-C", str(repo), "diff", "--quiet", intro, buggy, "--", o["file"]]).returncode == 0
        fixes.append({**o, "function": enclosing(src, o["line_start"]) if src else "", "unchanged_since_review": same})
    res["fixes"] = fixes
    for w in kept:
        w["line_hit"] = any(f["file"] == w["file"] and f["unchanged_since_review"]
                            and f["line_start"] - 2 <= w["line"] <= f["line_end"] + 2 for f in fixes)
        w["function_hit"] = any(f["file"] == w["file"] and f["function"] and f["function"] == w["function"]
                                for f in fixes)
    diff = git(repo, "diff", "--unified=3", "--no-color", intro + "^", intro)
    scores, err = score_with_jev(diff, kept)
    for w in kept:
        w["jev"] = scores.get(w["id"])
    res["jev_error"] = err
    res["warnings"] = kept
    return res


def safe(e):
    try:
        return analyze(e)
    except Exception as ex:  # noqa: BLE001
        return {"label": f"{e['project']}#{e['bug_id']}", "error": f"{type(ex).__name__}: {ex}", "warnings": []}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int)
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    entries = []
    for f in ("prepared_pilot30.json", "prepared_rest70.json"):
        entries += json.loads((ROOT / "bugsinpy_bench/dataset" / f).read_text())
    if a.only:
        entries = [e for e in entries if f"{e['project']}#{e['bug_id']}" in a.only]
    if a.limit:
        entries = entries[: a.limit]
    # One worker per project at a time: parallel worktree adds on one clone can collide.
    by_proj: dict[str, list] = {}
    for e in entries:
        by_proj.setdefault(e["project"], []).append(e)
    with ThreadPoolExecutor(6) as ex:
        groups = list(ex.map(lambda es: [safe(e) for e in es], by_proj.values()))
    results = sorted((r for g in groups for r in g), key=lambda r: r["label"])
    OUT.write_text(json.dumps(results, indent=1) + "\n")
    summarize(results)
    return 0


def summarize(results: list[dict]) -> None:
    n = len(results)
    errs = [r["label"] for r in results if "error" in r]
    jerr = [r["label"] for r in results if r.get("jev_error")]
    ws = [w for r in results for w in r["warnings"]]
    with_w = sum(1 for r in results if r["warnings"])
    print(f"bugs {n}, errors {len(errs)} {errs}, jev errors {len(jerr)}")
    print(f"warnings on added lines: {len(ws)} in {with_w} bugs (raw {sum(r.get('raw_warnings', 0) for r in results)})")
    for name, cut in (("all", -1), ("jev>=0.2", 0.2), ("jev>=0.5", 0.5)):
        sel = [w for w in ws if (w["jev"] or 0) >= cut] if cut >= 0 else ws
        bugs_line = {r["label"] for r in results for w in r["warnings"] if w in sel and w["line_hit"]}
        bugs_fn = {r["label"] for r in results for w in r["warnings"] if w in sel and (w["function_hit"] or w["line_hit"])}
        bugs_any = {r["label"] for r in results for w in r["warnings"] if w in sel}
        print(f"  {name:9s} warnings {len(sel):4d} in {len(bugs_any):3d} bugs; bugs with a line hit {len(bugs_line):2d}, "
              f"with a function hit {len(bugs_fn):2d}  {sorted(bugs_fn)}")


if __name__ == "__main__":
    raise SystemExit(main())
