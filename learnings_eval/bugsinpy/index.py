"""Load learnings.json into the learnings store the reviewer reads.

One collection per upstream repo (learnings__<owner>_<name>), the same
names the reviewer derives from the checkout's git remote, so a later
reviewer run on these bugs reads exactly these learnings. Point ids are
deterministic per learning id, so re-running overwrites, never
duplicates. Embeds each anchor's code with Voyage (document side), as
capture does.

Usage:
  uv run --python 3.11 python learnings_eval/bugsinpy/index.py --dry-run
  uv run --python 3.11 python learnings_eval/bugsinpy/index.py [--reset]
--reset deletes and recreates the touched collections first.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from learnings.qdrant_store import (  # noqa: E402
    LearningPayload, QdrantStore, collection_for, point_id_for,
)

CAPTURED_AT = "2026-11-26T00:00:00Z"


def payload(L: dict) -> LearningPayload:
    return LearningPayload(
        code_chunk_text=L["code_chunk_text"], learning_text=L["learning_text"],
        repo=L["repo"], pr_number=0, file_path=L["file_path"],
        line_start=L["line_start"], line_end=L["line_end"], chunk_kind="function",
        language="python", author="maintainer", captured_at=CAPTURED_AT,
        commit_sha=L["commit_sha"], bug_context=L.get("bug_context", ""),
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--reset", action="store_true")
    args = ap.parse_args()
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
    from learnings.config import load as load_cfg

    data = json.loads((HERE / "learnings.json").read_text())
    learnings = data["learnings"]
    by_coll: dict[str, list[dict]] = {}
    for L in learnings:
        by_coll.setdefault(collection_for(L["repo"]), []).append(L)
    print(f"{len(learnings)} learnings into {len(by_coll)} collections: "
          + ", ".join(f"{c} ({len(v)})" for c, v in sorted(by_coll.items())))
    if args.dry_run:
        return

    from learnings.voyage_client import VoyageClient

    cfg = load_cfg()
    store = QdrantStore(url=cfg.qdrant_url, api_key=cfg.qdrant_api_key)
    embedder = VoyageClient(api_key=cfg.voyage_api_key)
    for coll, items in sorted(by_coll.items()):
        if args.reset and store.client.collection_exists(coll):
            store.client.delete_collection(coll)
        texts = [L["code_chunk_text"] for L in items]
        vecs = []
        for i in range(0, len(texts), 32):  # stay well under Voyage's batch limits
            vecs += embedder.embed_batch(texts[i:i + 32], input_type="document")
        for L, vec in zip(items, vecs):
            store.upsert(coll, point_id=point_id_for(L["repo"], L["id"]),
                         vector=vec, payload=payload(L))
        print(f"  {coll}: {len(items)} upserted")


if __name__ == "__main__":
    main()
