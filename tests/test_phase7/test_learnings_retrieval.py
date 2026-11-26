"""Phase 7.1 — Jev manages more of learnings retrieval.

- retrieval goes down to a lower cosine floor (0.60) when Jev judges,
  with a cap on how many hits reach Jev; the old 0.78 floor is re-applied
  if Jev is off or fails, so the Haiku path is unchanged;
- each hit is judged against the diff of the files that retrieved it,
  so a learning captured on another file is judged, not waved through;
- a hit with no diff to judge against still gets the injection check;
- the agent's search_learnings tool is judged against its query.

No network: `shared.jev.ask` is stubbed, as in test_jev_judge.py.
"""
from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from learnings import jev_judge
from learnings.ast_chunker import Chunk
from learnings.qdrant_store import Hit
from shared import jev, learnings_prompt
from shared.learnings import (
    applicability_filter, retrieve_for_diff, search_tool_handler,
)

DIFF = (
    "diff --git a/a.py b/a.py\n+++ b/a.py\n@@ -1 +1 @@\n+x = retry(3)\n"
    "diff --git a/b.py b/b.py\n+++ b/b.py\n@@ -1 +1 @@\n+y = retry(5)\n"
)


def _hit(i: int, file_path: str = "a.py", score: float | None = None,
         matched: tuple[str, ...] = ()) -> Hit:
    return Hit(point_id=str(i), score=0.9 - i / 100 if score is None else score,
               matched_files=matched, payload={
                   "learning_text": f"lesson {i}", "file_path": file_path,
                   "line_start": 1, "line_end": 2, "code_chunk_text": "x = retry(1)",
               })


@pytest.fixture
def jev_says(monkeypatch):
    def install(answers: dict):
        calls: list[dict] = []

        def fake_ask(state, questions, *, timeout=10.0, client=None):
            calls.append({"state": state, "questions": questions})
            answer = answers[state["past_learning"]["text"]]
            if isinstance(answer, Exception):
                raise answer
            return SimpleNamespace(nouls={
                name: SimpleNamespace(noul=answer.get(name, 0.02)) for name in questions
            })

        monkeypatch.setenv("TYPESAFE_API_KEY", "test-key")
        monkeypatch.setattr(jev, "ask", fake_ask)
        return calls
    return install


def _haiku(word: str) -> MagicMock:
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(content=[SimpleNamespace(text=word)])
    return client


# --- floor and pool ---------------------------------------------------------


def _cfg(**kw):
    base = dict(threshold=0.78, filter_enabled=True)
    return SimpleNamespace(**{**base, **kw})


def test_jev_on_retrieves_down_to_the_lower_floor_with_a_pool_cap(monkeypatch):
    monkeypatch.setenv("TYPESAFE_API_KEY", "k")
    assert learnings_prompt.retrieval_plan(_cfg()) == (0.60, 15)


def test_without_jev_the_old_floor_and_no_cap(monkeypatch):
    assert learnings_prompt.retrieval_plan(_cfg()) == (0.78, None)
    monkeypatch.setenv("TYPESAFE_API_KEY", "k")
    # Filter switched off: cosine is the only gate again.
    assert learnings_prompt.retrieval_plan(_cfg(filter_enabled=False)) == (0.78, None)


def test_floor_and_pool_are_overridable(monkeypatch):
    monkeypatch.setenv("TYPESAFE_API_KEY", "k")
    monkeypatch.setenv("LEARNINGS_JEV_VECTOR_FLOOR", "0.5")
    monkeypatch.setenv("LEARNINGS_JEV_POOL_MAX", "8")
    assert learnings_prompt.retrieval_plan(_cfg()) == (0.5, 8)


def test_jev_failure_reapplies_the_no_judge_floor_before_haiku(jev_says):
    jev_says({"lesson 0": RuntimeError("down"), "lesson 1": {}})
    haiku = _haiku("yes")
    hits = [_hit(0, score=0.85), _hit(1, score=0.65)]
    out = applicability_filter(hits, anthropic_client=haiku, diff_summary=DIFF,
                               fallback_floor=0.78)
    assert [h.point_id for h in out] == ["0"]
    assert haiku.messages.create.call_count == 1   # the 0.65 hit never reached Haiku


def test_low_cosine_hit_that_applies_outranks_a_close_one_that_does_not(jev_says):
    jev_says({"lesson 0": {"applies": 0.1}, "lesson 1": {"applies": 0.9}})
    hits = [_hit(0, score=0.83), _hit(1, score=0.62)]
    out = applicability_filter(hits, anthropic_client=_haiku("no"), diff_summary=DIFF,
                               fallback_floor=0.78)
    assert [h.point_id for h in out] == ["1"]


# --- judge against the code that matched -------------------------------------


def test_retrieve_records_which_changed_files_matched_each_hit():
    store = MagicMock()
    store.search.side_effect = [[_hit(0, score=0.7)], [_hit(0, score=0.8), _hit(1, score=0.5)]]
    embedder = MagicMock()
    embedder.embed_one.return_value = [0.0]
    chunks = [Chunk("a", "function", 1, 2, file_path="a.py"),
              Chunk("b", "function", 1, 2, file_path="b.py")]
    out = retrieve_for_diff(repo="o/r", chunks=chunks, store=store, embedder=embedder,
                            threshold=0.6)
    assert [(h.point_id, h.score, h.matched_files) for h in out] == [("0", 0.8, ("a.py", "b.py"))]


def test_learning_from_another_file_is_judged_against_the_matching_file(jev_says):
    calls = jev_says({"lesson 0": {"applies": 0.8}})
    out = applicability_filter([_hit(0, "old/elsewhere.py", matched=("b.py",))],
                               anthropic_client=_haiku("no"), diff_summary=DIFF)
    assert [h.point_id for h in out] == ["0"]
    state = calls[0]["state"]
    assert state["new_diff"]["files"] == ["b.py"]
    assert "retry(5)" in state["new_diff"]["diff"] and "retry(3)" not in state["new_diff"]["diff"]


def test_own_file_and_matched_files_are_judged_together(jev_says):
    calls = jev_says({"lesson 0": {"applies": 0.8}})
    applicability_filter([_hit(0, "a.py", matched=("b.py", "a.py"))],
                         anthropic_client=_haiku("no"), diff_summary=DIFF)
    assert calls[0]["state"]["new_diff"]["files"] == ["b.py", "a.py"]


def test_unjudged_hit_with_an_injection_is_dropped(jev_says):
    jev_says({"lesson 0": {"injection": 0.95}, "lesson 1": {"applies": 0.6}})
    out = applicability_filter([_hit(0, "gone.py"), _hit(1)],
                               anthropic_client=_haiku("yes"), diff_summary=DIFF)
    assert [h.point_id for h in out] == ["1"]


# --- search_learnings tool ----------------------------------------------------


def _store(hits):
    store = MagicMock()
    store.search.return_value = hits
    embedder = MagicMock()
    embedder.embed_one.return_value = [0.0]
    return store, embedder


def test_search_tool_reranks_by_relevance_and_drops_injections(jev_says):
    calls = jev_says({
        "lesson 0": {"relevant": 0.2},
        "lesson 1": {"relevant": 0.7},
        "lesson 2": {"relevant": 0.9, "injection": 0.9},
        "lesson 3": {"relevant": 0.95},
    })
    store, embedder = _store([_hit(i) for i in range(4)])
    xml = search_tool_handler(query="retry backoff", repo="o/r", store=store,
                              embedder=embedder, k=2)
    assert store.search.call_args.kwargs["k"] == 4   # 2k candidates for Jev
    assert xml.index("lesson 3") < xml.index("lesson 1")
    assert "lesson 0" not in xml and "lesson 2" not in xml
    assert calls[0]["state"]["search_query"] == "retry backoff"


def test_search_tool_falls_back_to_vector_order_when_jev_fails(jev_says):
    jev_says({"lesson 0": {}, "lesson 1": RuntimeError("down"), "lesson 2": {}})
    store, embedder = _store([_hit(i) for i in range(3)])
    xml = search_tool_handler(query="q", repo="o/r", store=store, embedder=embedder, k=2)
    assert "lesson 0" in xml and "lesson 1" in xml and "lesson 2" not in xml


def test_search_tool_without_jev_is_unchanged():
    store, embedder = _store([_hit(i) for i in range(3)])
    xml = search_tool_handler(query="q", repo="o/r", store=store, embedder=embedder, k=3)
    assert store.search.call_args.kwargs["k"] == 3 and xml.count("<item ") == 3


# --- request shapes the real SDK accepts --------------------------------------


@pytest.mark.parametrize("kind", ["search", "injection_only"])
def test_new_requests_are_accepted_by_the_real_sdk(kind):
    pytest.importorskip("typesafe_sdk")
    import json

    import httpx2
    from typesafe_sdk import TypeSafeClient

    seen: dict = {}
    names = (["relevant", "injection", "suppression"] if kind == "search"
             else ["injection", "suppression"])

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen["body"] = json.loads(request.content)
        return httpx2.Response(200, json={
            "model": "jev-1", "usage": {"input_tokens": 50, "output_tokens": 2},
            "answers": {n: {"type": "noul", "noul": 0.4} for n in names},
        })

    with TypeSafeClient(api_key="k", compression=False,
                        transport=httpx2.MockTransport(handler)) as client:
        if kind == "search":
            v = jev_judge.judge_search("retry", [_hit(0).payload], client=client)[0]
            assert set(seen["body"]["state"]) == {"search_query", "past_learning"}
        else:
            v = jev_judge.judge_hit(_hit(0).payload, "", client=client)
            assert set(seen["body"]["state"]) == {"past_learning"}
    assert set(v.answers) == set(names)
    assert all(q["type"] == "noul" for q in seen["body"]["questions"].values())


# --- local Qdrant ----------------------------------------------------------


def test_local_store_roundtrips_without_a_server(tmp_path):
    from learnings.qdrant_store import LearningPayload, QdrantStore

    store = QdrantStore(url=f"file:{tmp_path}", api_key="")
    payload = LearningPayload(
        code_chunk_text="x", learning_text="lesson", repo="o/r", pr_number=1,
        file_path="a.py", line_start=1, line_end=2, chunk_kind="function",
        language="python", author="m", captured_at="2026-01-01T00:00:00Z", commit_sha="c")
    vec = [1.0] + [0.0] * 1023
    store.upsert("learnings__o_r", point_id="00000000-0000-0000-0000-000000000001",
                 vector=vec, payload=payload)
    hits = store.search("learnings__o_r", query_vector=vec, k=3)
    assert [h.payload["learning_text"] for h in hits] == ["lesson"]
    assert hits[0].score > 0.99


def test_config_needs_no_qdrant_key_in_local_mode(monkeypatch):
    from learnings import config

    for k, v in {"VOYAGE_API_KEY": "v", "ANTHROPIC_API_KEY": "a",
                 "QDRANT_URL": "file:/tmp/x"}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.delenv("QDRANT_API_KEY", raising=False)
    assert config.load().qdrant_url == "file:/tmp/x"



# --- suppression and risk (Phase 7.2) ------------------------------------------


def test_a_suppression_never_reaches_the_prompt_however_well_it_applies(jev_says):
    jev_says({"lesson 0": {"applies": 0.95, "suppression": 0.9},
              "lesson 1": {"applies": 0.6}})
    out = applicability_filter([_hit(0), _hit(1)], anthropic_client=_haiku("yes"),
                               diff_summary=DIFF)
    assert [h.point_id for h in out] == ["1"]


def test_suppressions_can_be_let_through(jev_says, monkeypatch):
    monkeypatch.setenv("LEARNINGS_JEV_SUPPRESSION_MAX", "1.0")
    jev_says({"lesson 0": {"applies": 0.95, "suppression": 0.9}})
    out = applicability_filter([_hit(0)], anthropic_client=_haiku("no"), diff_summary=DIFF)
    assert [h.point_id for h in out] == ["0"]


def test_unjudged_suppression_is_dropped(jev_says):
    jev_says({"lesson 0": {"suppression": 0.9}, "lesson 1": {"applies": 0.6}})
    out = applicability_filter([_hit(0, "gone.py"), _hit(1)],
                               anthropic_client=_haiku("yes"), diff_summary=DIFF)
    assert [h.point_id for h in out] == ["1"]


def test_search_tool_drops_suppressions(jev_says):
    jev_says({"lesson 0": {"relevant": 0.9, "suppression": 0.95},
              "lesson 1": {"relevant": 0.8}})
    store, embedder = _store([_hit(0), _hit(1)])
    xml = search_tool_handler(query="q", repo="o/r", store=store, embedder=embedder, k=2)
    assert "lesson 1" in xml and "lesson 0" not in xml


@pytest.mark.parametrize("rank, order", [("applies", ["0", "1"]), ("risk", ["1", "0"])])
def test_ranking_key_is_switchable(jev_says, monkeypatch, rank, order):
    monkeypatch.setenv("LEARNINGS_JEV_RANK", rank)
    jev_says({"lesson 0": {"applies": 0.9, "risk": 0.2},
              "lesson 1": {"applies": 0.8, "risk": 0.9}})
    out = applicability_filter([_hit(0), _hit(1)], anthropic_client=_haiku("no"),
                               diff_summary=DIFF)
    assert [h.point_id for h in out] == order
