"""Serving-service fallback tests without loading real models."""

from __future__ import annotations

import json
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


def test_service_writes_structured_log_without_raw_question(tmp_path) -> None:
    log_path = tmp_path / "serving.jsonl"

    def runner(*args: Any, **kwargs: Any) -> dict:
        return {"answer": dict(ANSWER), "schema_valid": True, "latency_ms": 12.5}

    service = ServingService(
        generator_factory=lambda config: object(),
        retriever_factory=lambda config: object(),
        verifier_factory=lambda model: object(),
        log_path=log_path,
    )
    service._runner = runner

    result = service.ask(
        "How long is the secret cake baked?",
        config_id="b6_redteam",
        query_id="adhoc",
        filters={"year_min": 1887, "year_max": 1887},
    )
    assert result["request_id"]
    records = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert len(records) == 1
    record = records[0]
    assert record["config_id"] == "b6_redteam"
    assert record["query_id"] == "adhoc"
    assert record["filters"] == {"year_min": 1887, "year_max": 1887}
    assert record["request_id"] == result["request_id"]
    assert "secret cake" not in log_path.read_text(encoding="utf-8")
    assert len(record["question_sha256"]) == 64


def test_service_health_state_tracks_loaded_objects() -> None:
    service = ServingService(
        generator_factory=lambda config: object(),
        retriever_factory=lambda config: object(),
        verifier_factory=lambda model: object(),
    )
    service._runner = lambda *args, **kwargs: {
        "answer": dict(ANSWER),
        "schema_valid": True,
        "retrieved": [{"passage_id": "p1"}],
    }
    assert service.health_state()["model_loaded"] is False
    service.ask("question", config_id="b6_redteam")
    state = service.health_state()
    assert state["model_loaded"] is True
    assert state["index_loaded"] is True


def test_get_run_reads_summary_and_rejects_traversal(tmp_path) -> None:
    run_dir = tmp_path / "b4"
    run_dir.mkdir()
    (run_dir / "summary.json").write_text('{"overall": {"n": 50}}', encoding="utf-8")
    service = ServingService(runs_dir=tmp_path)
    payload = service.get_run("b4")
    assert payload["run_id"] == "b4"
    assert payload["summary"]["overall"]["n"] == 50
    assert payload["manifest"] is None

    try:
        service.get_run("../b4")
    except KeyError:
        pass
    else:  # pragma: no cover - explicit failure path
        raise AssertionError("path traversal should be rejected")


def test_get_run_resolves_final_test50_subdir_and_parent_manifest(tmp_path) -> None:
    final_dir = tmp_path / "final-test50"
    run_dir = final_dir / "b4"
    run_dir.mkdir(parents=True)
    (run_dir / "summary.json").write_text('{"overall": {"n": 50}}', encoding="utf-8")
    (final_dir / "manifest.json").write_text('{"run_id": "w4-final-7x50-s1"}', encoding="utf-8")
    service = ServingService(runs_dir=tmp_path)
    payload = service.get_run("b4")
    assert payload["run_id"] == "b4"
    assert payload["manifest"]["run_id"] == "w4-final-7x50-s1"
