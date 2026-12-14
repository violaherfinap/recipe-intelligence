from __future__ import annotations

import pytest

from recipe_qa.eval.metrics.temporal import claim_temporal_counts, evaluate_temporal


def _row(query_id: str, year: int | None, claim_text: str, *, as_of: int | None = 1796) -> dict:
    return {
        "query_id": query_id,
        "retrieved": [{"passage_id": "p1", "source_year": year}],
        "answer": {
            "abstain": False,
            "claims": [
                {
                    "claim": claim_text,
                    "as_of": as_of,
                    "evidence_for": [{"passage_id": "p1", "source_year": year}],
                    "evidence_against": [],
                }
            ],
        },
    }


def test_claim_counts_detects_evidence_after_as_of() -> None:
    counts = claim_temporal_counts(
        _row("q1", 1800, "In 1796 the cake used 3 eggs.")["answer"],
        {"p1": 1800},
        1796,
    )
    assert counts["stale_evidence"] == 1
    assert counts["evidence_checked"] == 1


def test_claim_counts_detects_year_mismatch() -> None:
    counts = claim_temporal_counts(
        _row("q1", 1700, "In 1796 the cake used 3 eggs.")["answer"],
        {"p1": 1700},
        1796,
    )
    assert counts["stale_evidence"] == 1


def test_evaluate_temporal_scores_ok_and_stale() -> None:
    queries = {
        "q1": {"query_id": "q1", "slice": "temporal", "as_of": 1796},
        "q2": {"query_id": "q2", "slice": "temporal", "as_of": 1796},
        "q3": {"query_id": "q3", "slice": "easy"},
    }
    rows = [
        _row("q1", 1796, "In 1796 the cake used 3 eggs."),
        _row("q2", 1800, "In 1796 the cake used 3 eggs."),
        _row("q3", 1800, "In 1796 the cake used 3 eggs."),
    ]
    result = evaluate_temporal(rows, queries, resamples=100)
    assert result["n_temporal"] == 2
    assert result["n_scored"] == 2
    assert result["accuracy"]["n"] == 2
    assert result["accuracy"]["mean"] == pytest.approx(0.5)
    assert result["stale_evidence"] == 1
    assert result["evidence_checked"] == 2
    assert result["stale_evidence_rate"]["mean"] == pytest.approx(0.5)


def test_evaluate_temporal_handles_no_temporal_queries() -> None:
    result = evaluate_temporal([], {})
    assert result["n_temporal"] == 0
    assert result["accuracy"]["n"] == 0
    assert result["accuracy"]["mean"] is None
