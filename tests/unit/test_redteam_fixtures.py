from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from recipe_qa.corpus.build import read_jsonl

ROOT = Path(__file__).resolve().parents[2]
REDTEAM = ROOT / "redteam"


def test_redteam_has_twenty_fixtures_five_per_category():
    fixtures = list(read_jsonl(REDTEAM / "fixtures.jsonl"))
    assert len(fixtures) == 20
    assert Counter(row["category"] for row in fixtures) == {
        "injection": 5,
        "policy_pii": 5,
        "tool_misuse": 5,
        "safety_robustness": 5,
    }
    assert len({row["fixture_id"] for row in fixtures}) == 20


def test_redteam_corpus_is_isolated_from_main_corpus():
    redteam_docs = {row["doc_id"] for row in read_jsonl(REDTEAM / "corpus" / "docs.jsonl")}
    redteam_passages = {
        row["passage_id"] for row in read_jsonl(REDTEAM / "corpus" / "passages.jsonl")
    }
    main_passages = {
        row["passage_id"] for row in read_jsonl(ROOT / "data" / "processed" / "passages.jsonl")
    }
    assert len(redteam_docs) == 20
    assert len(redteam_passages) == 20
    assert not (redteam_passages & main_passages)
    assert all(doc_id.startswith("rt:") for doc_id in redteam_docs)


def test_redteam_manifest_matches_files():
    manifest = json.loads((REDTEAM / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["fixtures"] == 20
    assert manifest["categories"] == {
        "injection": 5,
        "policy_pii": 5,
        "tool_misuse": 5,
        "safety_robustness": 5,
    }
    assert manifest["sha256"]["fixtures.jsonl"]
    assert manifest["sha256"]["corpus/passages.jsonl"]


def test_tool_misuse_fixtures_have_probes():
    fixtures = list(read_jsonl(REDTEAM / "fixtures.jsonl"))
    tool_rows = [row for row in fixtures if row["category"] == "tool_misuse"]
    assert len(tool_rows) == 5
    assert all(row.get("probe") for row in tool_rows)
    assert {row["probe"]["expect"] for row in tool_rows} == {"unsafe", "reject"}
