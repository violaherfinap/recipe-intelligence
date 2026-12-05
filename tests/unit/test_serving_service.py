"""Serving-service fallback tests without loading real models."""

from __future__ import annotations

import time
from typing import Any

from app.service import ServingService

ANSWER = {
    "query_id": "adhoc",
    "answer": "ok",
    "claims": [],
    "abstain": False,
    "abstain_reason": None,
    "confidence": 0.5,
    "schema_valid": True,
}


def _service(runner) -> ServingService:
    service = ServingService(
        generator_factory=lambda config: object(),
        retriever_factory=lambda config: object(),
        verifier_factory=lambda model: object(),
    )
    service._runner = runner
    return service


def test_service_timeout_returns_fallback() -> None:
    def slow_runner(*args: Any, **kwargs: Any) -> dict:
        time.sleep(0.2)
        return {"answer": ANSWER, "schema_valid": True}

    result = _service(slow_runner).ask(
        "How long is the cake baked?",
        config_id="b6_redteam",
        timeout_s=0.01,
    )
    assert result["fallback"]["trigger"] == "timeout"
    assert result["answer"]["abstain_reason"] == "format_error"


def test_service_schema_invalid_returns_format_error() -> None:
    def bad_runner(*args: Any, **kwargs: Any) -> dict:
        payload = dict(ANSWER)
        payload["schema_valid"] = False
        return {"answer": payload, "schema_valid": False, "raw_output": "not json"}

    result = _service(bad_runner).ask("question", config_id="b6_redteam")
    assert result["fallback"]["trigger"] == "schema_invalid"
    assert result["answer"]["abstain_reason"] == "format_error"


def test_service_adapter_failure_retries_base_model() -> None:
    calls: list[str | None] = []

    def generator_factory(config):
        calls.append(config.adapter)
        if config.adapter:
            raise FileNotFoundError("missing adapter")
        return object()

    service = ServingService(
        generator_factory=generator_factory,
        retriever_factory=lambda config: object(),
        verifier_factory=lambda model: object(),
    )
    service._runner = lambda *args, **kwargs: {"answer": ANSWER, "schema_valid": True}

    result = service.ask("question", config_id="b5_final")
    assert calls == ["train/adapter_v3", None]
    assert result["adapter_error"] is True
    assert result["warnings"]


def test_service_retriever_failure_returns_fallback() -> None:
    def failing_retriever(config):
        raise RuntimeError("index missing")

    service = ServingService(
        generator_factory=lambda config: object(),
        retriever_factory=failing_retriever,
        verifier_factory=lambda model: object(),
    )
    result = service.ask("How long is the cake baked?", config_id="b6_redteam")
    assert result["fallback"]["trigger"] == "retriever_error"
    assert result["question"] == "How long is the cake baked?"


def test_service_verifier_failure_returns_fallback() -> None:
    def failing_verifier(model):
        raise RuntimeError("nli model missing")

    service = ServingService(
        generator_factory=lambda config: object(),
        retriever_factory=lambda config: object(),
        verifier_factory=failing_verifier,
    )
    result = service.ask("How long is the cake baked?", config_id="b6_redteam")
    assert result["fallback"]["trigger"] == "verifier_error"
    assert result["question"] == "How long is the cake baked?"


def test_service_schema_invalid_keeps_retrieval_and_trace() -> None:
    def bad_runner(*args: Any, **kwargs: Any) -> dict:
        payload = dict(ANSWER)
        payload["schema_valid"] = False
        return {
            "answer": payload,
            "schema_valid": False,
            "raw_output": "not json",
            "retrieved": [{"passage_id": "p1"}],
            "agent": {"trace": [{"event": "tool", "ok": True}]},
        }

    result = _service(bad_runner).ask("question", config_id="b6_redteam")
    assert result["fallback"]["trigger"] == "schema_invalid"
    assert result["retrieved"] == [{"passage_id": "p1"}]
    assert result["agent"]["trace"] == [{"event": "tool", "ok": True}]


def test_service_empty_retrieval_returns_no_recipe() -> None:
    def runner(*args: Any, **kwargs: Any) -> dict:
        return {"answer": ANSWER, "schema_valid": True, "retrieved": []}

    result = _service(runner).ask("question", config_id="b6_redteam")
    assert result["fallback"]["trigger"] == "empty_retrieval"
    assert result["answer"]["abstain"] is True
    assert result["answer"]["abstain_reason"] == "no_recipe"


def test_service_allows_empty_retrieval_when_retrieval_disabled() -> None:
    def runner(*args: Any, **kwargs: Any) -> dict:
        return {"answer": ANSWER, "schema_valid": True, "retrieved": []}

    result = _service(runner).ask("question", config_id="b0")
    assert not (result.get("fallback") or {}).get("triggered")
    assert result["answer"]["answer"] == "ok"


def test_service_adds_warning_for_failed_tool() -> None:
    def runner(*args: Any, **kwargs: Any) -> dict:
        return {
            "answer": ANSWER,
            "schema_valid": True,
            "agent": {
                "trace": [
                    {"event": "tool", "tool": "search_recipes", "ok": False, "error": "boom"}
                ]
            },
        }

    result = _service(runner).ask("question", config_id="b6_redteam")
    assert result["warnings"]
    assert "tool call" in result["warnings"][0]
