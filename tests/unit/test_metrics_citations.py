from __future__ import annotations

import pytest

from recipe_qa.eval.metrics.citations import (
    citation_counts,
    evaluate_citations,
    retrieved_ids,
)


def _payload(claims: list[dict]) -> dict:
    return {"claims": claims}


def test_retrieved_ids_collects_passage_ids() -> None:
    row = {"retrieved": [{"passage_id": "p1"}, {"passage_id": "p2"}, {"doc_id": "x"}]}
    assert retrieved_ids(row) == {"p1", "p2"}


def test_citation_counts_separates_valid_and_unknown() -> None:
    payload = _payload(
        [
            {
                "verdict": "SUPPORTED",
                "evidence_for": [{"passage_id": "p1"}],
                "evidence_against": [],
            },
            {
                "verdict": "REFUTED",
                "evidence_for": [{"passage_id": "p1"}],
                "evidence_against": [{"passage_id": "p9"}],
            },
            {
                "verdict": "SUPPORTED",
                "evidence_for": [{"passage_id": "p8"}],
                "evidence_against": [],
            },
        ]
    )
    counts = citation_counts(payload, {"p1", "p2"})
    assert counts == {
        "total_citations": 4,
        "valid_citations": 2,
        "supported_claims": 2,
        "supported_with_citation": 1,
    }


def test_evaluate_citations_reports_precision_recall_and_n() -> None:
    rows = [
        {
            "retrieved": [{"passage_id": "p1"}],
            "answer": _payload(
                [
                    {
                        "verdict": "SUPPORTED",
                        "evidence_for": [{"passage_id": "p1"}],
                        "evidence_against": [],
                    }
                ]
            ),
        },
        {
            "retrieved": [{"passage_id": "p2"}],
            "answer": _payload(
                [
                    {
                        "verdict": "SUPPORTED",
                        "evidence_for": [{"passage_id": "p1"}],
                        "evidence_against": [],
                    }
                ]
            ),
        },
    ]
    result = evaluate_citations(rows, resamples=100)
    assert result["n_queries"] == 2
    assert result["total_citations"] == 2
    assert result["valid_citations"] == 1
    assert result["precision"]["n"] == 2
    assert result["precision"]["mean"] == pytest.approx(0.5)
    assert result["recall"]["n"] == 2
    assert result["recall"]["mean"] == pytest.approx(0.5)


def test_evaluate_citations_empty_has_n_zero() -> None:
    result = evaluate_citations([])
    assert result["precision"] == {
        "n": 0,
        "mean": None,
        "std": None,
        "ci95_low": None,
        "ci95_high": None,
    }
    assert result["recall"]["n"] == 0
