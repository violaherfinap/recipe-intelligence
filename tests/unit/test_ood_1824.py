"""Unit tests for the OOD 1824 slicer."""

from __future__ import annotations

import json

from tools.ood_1824 import is_1824, load_queries, summarize


def _write_jsonl(path, rows) -> None:
    path.write_text(
        "".join(json.dumps(row) + "\n" for row in rows),
        encoding="utf-8",
    )


def test_is_1824_uses_text_as_of_and_filter() -> None:
    assert is_1824({"text": "How long does the 1824 ginger beer stand?"})
    assert is_1824({"text": "anything", "as_of": 1824})
    assert is_1824(
        {"text": "anything", "filter": {"year_min": 1824, "year_max": 1824}}
    )
    assert not is_1824({"text": "How long is the 1796 cake baked?"})


def test_load_queries_marks_train_and_test(tmp_path) -> None:
    train = tmp_path / "queries_train.jsonl"
    test = tmp_path / "queries_test.jsonl"
    _write_jsonl(
        train,
        [
            {"query_id": "q1", "text": "1824 train query", "slice": "easy"},
            {"query_id": "q2", "text": "1796 train query", "slice": "easy"},
        ],
    )
    _write_jsonl(
        test,
        [{"query_id": "q3", "text": "query for 1871", "slice": "temporal"}],
    )

    queries = load_queries([train, test])

    assert set(queries) == {"q1"}
    assert queries["q1"]["split"] == "train"


def test_summarize_counts_answered_and_abstain() -> None:
    rows = [
        {
            "query_id": "a",
            "schema_valid": True,
            "slice": "easy",
            "answer": {"abstain": False, "answer": "ok"},
        },
        {
            "query_id": "b",
            "schema_valid": True,
            "slice": "easy",
            "answer": {"abstain": True, "abstain_reason": "not_specified"},
        },
        {
            "query_id": "c",
            "schema_valid": False,
            "slice": "temporal",
            "answer": {"abstain": True, "abstain_reason": "format_error"},
        },
    ]

    summary = summarize(rows)

    assert summary["n"] == 3
    assert summary["schema_valid"] == 2
    assert summary["abstain"] == 2
    assert summary["answered"] == 1
    assert summary["answered_query_ids"] == ["a"]
    assert summary["per_slice"]["easy"] == {"n": 2, "abstain": 1, "answered": 1}
