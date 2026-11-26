"""BugsInPy retrieval eval: offline replay and report (no API calls)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parents[2] / "learnings_eval" / "bugsinpy" / "eval_retrieval.py"
spec = importlib.util.spec_from_file_location("eval_retrieval", _P)
ev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev)

TH = dict(applies_min=0.3, injection_max=0.7, pool_max=15)


def _h(pid, cos, applies=None, inj=0.02):
    ans = None if applies is None else {"applies": applies, "injection": inj}
    return {"point_id": pid, "cosine": cos, "matched_files": [], "route": None, "answers": ans}


def test_jev_reorders_and_filters_while_cosine_only_takes_the_nearest():
    hits = [_h("near", 0.85, 0.1), _h("inj", 0.8, 0.9, inj=0.95), _h("use", 0.62, 0.9)]
    cos = ev.final_list(hits, 0.78, jev=False, pool=15, applies_min=0.3, injection_max=0.7)
    assert [h["point_id"] for h in cos] == ["near", "inj"]
    jev = ev.final_list(hits, 0.6, jev=True, pool=15, applies_min=0.3, injection_max=0.7)
    assert [h["point_id"] for h in jev] == ["use"]


def test_pool_cap_limits_what_jev_sees():
    hits = [_h(str(i), 0.9 - i / 100, 0.5) for i in range(5)]
    out = ev.final_list(hits, 0.5, jev=True, pool=2, applies_min=0.3, injection_max=0.7)
    assert {h["point_id"] for h in out} == {"0", "1"}


def test_report_counts_useful_found_and_suppression_leaked():
    run = {
        "started": "t", "thresholds": TH,
        "learnings_index": [
            {"point_id": "u", "id": "L0", "kind": "useful", "bug": "p#1", "collection": "c"},
            {"point_id": "s", "id": "L1", "kind": "suppression", "bug": "p#1", "collection": "c"},
        ],
        "bugs": [{"bug": "p#1", "n_chunks": 1, "jev_error": None,
                  "hits": [_h("s", 0.9, 0.8), _h("u", 0.65, 0.9)]}],
    }
    md = ev.report(run)
    assert "| cosine only, floor 0.78 | 0/1 | 1/1 | 0 |" in md
    assert "| Jev, floor 0.6 | 1/1 | 1/1 | 0 |" in md   # Jev keeps the suppression: it "applies"
