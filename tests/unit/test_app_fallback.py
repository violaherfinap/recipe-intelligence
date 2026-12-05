"""Unit tests for serving fallback behavior."""

from __future__ import annotations

from app.fallback import (
    add_warning,
    empty_retrieval_answer,
    fallback_answer,
    mark_adapter_error,
    schema_invalid_answer,
    timeout_answer,
)


def test_empty_retrieval_uses_no_recipe() -> None:
    result = empty_retrieval_answer("q1")
    assert result["answer"]["abstain"] is True
    assert result["answer"]["abstain_reason"] == "no_recipe"
    assert result["fallback"]["trigger"] == "empty_retrieval"
    assert result["schema_valid"] is True


def test_timeout_uses_format_error_and_flag() -> None:
    result = timeout_answer("q1", 120)
    assert result["answer"]["abstain"] is True
    assert result["answer"]["abstain_reason"] == "format_error"
    assert result["timeout"] is True
    assert result["timeout_s"] == 120
    assert result["fallback"]["trigger"] == "timeout"


def test_schema_invalid_uses_format_error() -> None:
    result = schema_invalid_answer("q1", "bad json")
    assert result["answer"]["abstain_reason"] == "format_error"
    assert result["fallback"]["trigger"] == "schema_invalid"
    assert "bad json" in result["fallback"]["message"]


def test_add_warning_keeps_existing_warnings() -> None:
    result = add_warning({"warnings": ["first"]}, "second")
    assert result["warnings"] == ["first", "second"]


def test_adapter_error_marks_result_and_warning() -> None:
    result = mark_adapter_error({"answer": {}}, "missing adapter")
    assert result["adapter_error"] is True
    assert result["adapter_error_message"] == "missing adapter"
    assert result["warnings"]


def test_generic_fallback_is_schema_valid_abstain() -> None:
    result = fallback_answer("q1", trigger="test", reason="format_error", message="why")
    assert result["answer"]["abstain"] is True
    assert result["answer"]["schema_valid"] is True
    assert result["schema_valid"] is True
