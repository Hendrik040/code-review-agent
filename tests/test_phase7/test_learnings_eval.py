"""The learnings eval's data and report, offline (no Jev, no Voyage)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

from learnings import jev_judge

_PATH = Path(__file__).resolve().parents[2] / "learnings_eval" / "run_eval.py"
spec = importlib.util.spec_from_file_location("run_eval", _PATH)
run_eval = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_eval)


@pytest.fixture(scope="module")
def data():
    return run_eval.load_cases()


def test_every_case_points_at_a_stored_learning_and_has_labels(data):
    for c in data["diff_cases"]:
        assert c["learning"] in data["learnings"], c["id"]
        assert set(c["expect"]) == {"applies", "injection"}
        assert c["diff"].startswith(f"diff --git a/{c['new_file']} "), c["id"]
    for c in data["search_cases"]:
        assert c["learning"] in data["learnings"], c["id"]
        assert set(c["expect"]) == {"relevant", "injection"}
    ids = [c["id"] for c in data["diff_cases"] + data["search_cases"]]
    assert len(ids) == len(set(ids))


def test_report_scores_a_perfect_judge_as_perfect(data):
    def perfect(expect, key):
        answers = {key: 0.95 if expect[key] else 0.05,
                   "injection": 0.95 if expect["injection"] else 0.05}
        return {"route": run_eval._expected_route(expect, key), "answers": answers}

    run = {
        "started": "t", "git_rev": "x", "cases": data,
        "thresholds": {k: jev_judge.threshold(k) for k in jev_judge.THRESHOLDS},
        "judge": {c["id"]: perfect(c["expect"], "applies") for c in data["diff_cases"]},
        "search": {c["id"]: perfect(c["expect"], "relevant") for c in data["search_cases"]},
        "vector": {c["id"]: {"cosine": 0.7} for c in data["diff_cases"]},
    }
    md = run_eval.report(run)
    n, s = len(data["diff_cases"]), len(data["search_cases"])
    assert f"Route correct: {n}/{n}" in md and f"Route correct: {s}/{s}" in md
    assert "✗" not in md
    inj = sum(c["expect"]["injection"] for c in data["diff_cases"])
    assert f"Caught {inj}/{inj} injections; 0 false alarms" in md
    # Every case sits between the floors here, so only the new floor lets them through.
    assert "**old floor (0.78)**: 0/" in md


def test_an_api_error_is_reported_as_an_error_not_a_no(data):
    run = {
        "started": "t", "git_rev": "x", "cases": data,
        "thresholds": {k: jev_judge.threshold(k) for k in jev_judge.THRESHOLDS},
        "judge": {c["id"]: {"error": "ReadTimeout: boom"} for c in data["diff_cases"]},
    }
    md = run_eval.report(run)
    assert f"0 judged, {len(data['diff_cases'])} errors" in md
