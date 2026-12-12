from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest

from recipe_qa.training.dataset import split_template_holdout
from recipe_qa.training.dataset_v3 import (
    DEFAULT_QUOTAS,
    extract_duration,
    extract_quantity,
    ingredient_terms,
)


def _read_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def test_extract_duration_and_quantity() -> None:
    doc = {
        "sections": {
            "directions": ["1. Bake the cake for half an hour."],
            "ingredients": ["- two cups of flour", "- three eggs"],
        }
    }
    assert extract_duration(doc) == "Bake the cake for half an hour"
    quantity = extract_quantity(doc)
    assert quantity is not None
    assert quantity[0] == "two cups of flour"
    assert quantity[1] == "flour"


def test_ingredient_terms_normalizes_common_terms() -> None:
    terms = ingredient_terms("- two cups of flour\n- three eggs\n- a pint of milk")
    assert {"flour", "eggs", "milk"} <= terms


def test_committed_dataset_v3_is_leak_free() -> None:
    dataset_path = Path("train/dataset_v3.jsonl")
    required = [
        dataset_path,
        Path("train/dataset_v3.sha256"),
        Path("data/processed/docs.jsonl"),
        Path("data/processed/passages.jsonl"),
        Path("benchmark/queries.jsonl"),
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        pytest.skip(f"required artifacts missing: {missing}")

    passages = {row["passage_id"]: row for row in _read_jsonl(Path("data/processed/passages.jsonl"))}
    queries = {row["text"] for row in _read_jsonl(Path("benchmark/queries.jsonl"))}
    examples = _read_jsonl(dataset_path)
    expected_hash = Path("train/dataset_v3.sha256").read_text(encoding="utf-8").split()[0]

    assert hashlib.sha256(dataset_path.read_bytes()).hexdigest() == expected_hash
    assert 600 <= len(examples) <= 800
    assert Counter(row["kind"] for row in examples) == Counter(DEFAULT_QUOTAS)

    for row in examples:
        assert row["split"] == "train"
        assert row["target"]["query_id"] == "q"
        assert row["template_id"].startswith(f"{row['kind']}_")
        assert len(row["evidence_passage_ids"]) >= 2
        assert row["query"] not in queries
        for passage_id in row["evidence_passage_ids"]:
            passage = passages[passage_id]
            assert passage["split"] == "train"
            assert int(passage["source_year"]) != 1824

    train, val, templates = split_template_holdout(examples, seed=42)
    assert train and val
    assert len(templates) == len(DEFAULT_QUOTAS)
    assert {row["template_id"] for row in train}.isdisjoint(
        {row["template_id"] for row in val}
    )
    assert {row["source_doc_id"] for row in train}.isdisjoint(
        {row["source_doc_id"] for row in val}
    )
