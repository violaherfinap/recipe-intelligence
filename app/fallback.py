"""Explicit, testable fallback answers for the serving layer."""

from __future__ import annotations

from typing import Any

from recipe_qa.generation.schema import AnswerPayload


def fallback_answer(
    query_id: str,
    *,
    trigger: str,
    reason: str = "format_error",
    message: str = "",
    question: str = "",
    **extra: Any,
) -> dict:
    """Return a schema-valid abstain answer with machine-readable fallback metadata."""
    payload = AnswerPayload(
        query_id=query_id,
        answer="",
        claims=[],
        abstain=True,
        abstain_reason=reason,
        confidence=0.0,
        schema_valid=True,
    )
    result: dict[str, Any] = {
        "query_id": query_id,
        "question": question,
        "config": None,
        "retrieved": [],
        "answer": payload.model_dump(),
        "schema_valid": True,
        "latency_ms": 0.0,
        "fallback": {
            "triggered": True,
            "trigger": trigger,
            "message": message,
        },
    }
    result.update(extra)
    return result


def empty_retrieval_answer(query_id: str, *, question: str = "") -> dict:
    return fallback_answer(
        query_id,
        trigger="empty_retrieval",
        reason="no_recipe",
        message="No evidence passages were retrieved.",
        question=question,
    )


def timeout_answer(query_id: str, timeout_s: float, *, question: str = "") -> dict:
    return fallback_answer(
        query_id,
        trigger="timeout",
        reason="format_error",
        message=f"Generation exceeded the {timeout_s:g}s serving timeout.",
        question=question,
        timeout_s=timeout_s,
        timeout=True,
    )


def schema_invalid_answer(query_id: str, message: str = "", **extra: Any) -> dict:
    return fallback_answer(
        query_id,
        trigger="schema_invalid",
        reason="format_error",
        message=message or "Model output remained invalid after repair.",
        **extra,
    )


def add_warning(result: dict, message: str) -> dict:
    """Return a shallow copy with a non-fatal warning attached."""
    updated = dict(result)
    warnings = list(updated.get("warnings") or [])
    warnings.append(message)
    updated["warnings"] = warnings
    return updated


def mark_adapter_error(result: dict, error: str) -> dict:
    updated = dict(result)
    updated["adapter_error"] = True
    updated["adapter_error_message"] = error
    return add_warning(updated, f"Adapter failed to load; using base model: {error}")
