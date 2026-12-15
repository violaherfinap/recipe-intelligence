from __future__ import annotations

import pytest

from recipe_qa.eval.metrics.evidence import evaluate_evidence, evidence_recall_at_k


def test_evidence_recall_counts_relevant_passages() -> None:
    relevance = {"a": 2, "b": 1, "z": 2}
    assert evidence_recall_at_k(["a", "x", "b"], relevance, k=3) == pytest.approx(2 / 3)
    assert evidence_recall_at_k(["a", "x", "b"], relevance, k=1) == pytest.approx(1 / 3)


def test_evidence_recall_supports_relevance_threshold() -> None:
    relevance = {"a": 2, "b": 1}
    assert evidence_recall_at_k(["b"], relevance, k=1, threshold=2) == 0.0
    assert evidence_recall_at_k(["a"], relevance, k=1, threshold=2) == 1.0


def test_evaluate_evidence_skips_queries_without_relevant() -> None:
    qrels = {"q1": {"a": 2}, "q2": {"x": 0}}
    rankings = {"q1": ["a"], "q2": ["x"]}
    result = evaluate_evidence(qrels, rankings, k=1, resamples=100)
    assert result["n"] == 1
    assert result["recall@1"]["n"] == 1
    assert result["recall@1"]["mean"] == pytest.approx(1.0)
    assert result["threshold"] == 1


def test_evaluate_evidence_empty_reports_n_zero() -> None:
    result = evaluate_evidence({}, {}, k=10)
    assert result["n"] == 0
    assert result["recall@10"]["n"] == 0
    assert result["recall@10"]["mean"] is None
