from __future__ import annotations

import pytest

from recipe_qa.eval.metrics.answer import (
    aggregate_correctness,
    apply_scores,
    build_score_template,
    correctness_summary,
    support_summary,
    validate_correctness,
    validate_support,
)


def test_validate_correctness_accepts_rubric_only() -> None:
    assert validate_correctness(0) == 0
    assert validate_correctness(2) == 2
    for bad in (3, -1, True, "1"):
        with pytest.raises(ValueError):
            validate_correctness(bad)


def test_validate_support_accepts_binary_only() -> None:
    assert validate_support(0) == 0
    assert validate_support(1) == 1
    for bad in (2, False, "1"):
        with pytest.raises(ValueError):
            validate_support(bad)


def test_correctness_summary_counts_rubric_levels() -> None:
    result = correctness_summary([0, 1, 1, 2], resamples=100, seed=0)
    assert result["n"] == 4
    assert result["mean"] == pytest.approx(1.0)
    assert result["count_0"] == 1
    assert result["count_1"] == 2
    assert result["count_2"] == 1


def test_support_summary_reports_n() -> None:
    result = support_summary([1, 1, 0], resamples=100)
    assert result["n"] == 3
    assert result["mean"] == pytest.approx(2 / 3)


def test_template_scores_and_aggregation() -> None:
    template = build_score_template(
        [
            {"sample_id": "s1", "config_id": "b2", "query_id": "q1", "answer": "a"},
            {"sample_id": "s2", "config_id": "b2", "query_id": "q2", "answer": "b"},
            {"sample_id": "s3", "config_id": "b4", "query_id": "q3", "answer": "c"},
        ]
    )
    assert [row["sample_id"] for row in template] == ["s1", "s2", "s3"]
    filled = apply_scores(
        template,
        [
            {"sample_id": "s1", "correctness": 2, "evidence_support": 1},
            {"sample_id": "s2", "correctness": 0, "evidence_support": 0},
        ],
    )
    assert filled[0]["correctness"] == 2
    assert filled[1]["evidence_support"] == 0
    assert filled[2]["correctness"] is None
    grouped = aggregate_correctness(filled)
    assert grouped["b2"]["n"] == 2
    assert grouped["b2"]["mean"] == pytest.approx(1.0)
    assert "b4" not in grouped


def test_template_requires_sample_id() -> None:
    with pytest.raises(ValueError):
        build_score_template([{"config_id": "b2"}])
