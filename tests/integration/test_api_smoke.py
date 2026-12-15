"""Smoke tests for the FastAPI serving layer with a stubbed pipeline."""

from __future__ import annotations

from typing import Any

from app.api import create_app
from fastapi.testclient import TestClient


class StubService:
    config_ids = ("b6_redteam", "b4")

    def list_configs(self) -> list[dict[str, Any]]:
        return [
            {"id": "b6_redteam", "agent": True, "adapter": None, "security": {}},
            {"id": "b4", "agent": False, "adapter": None, "security": {}},
        ]

    def ask(self, question: str, **kwargs: Any) -> dict[str, Any]:
        return {
            "query_id": kwargs.get("query_id", "adhoc"),
            "question": question,
            "config": kwargs.get("config_id"),
            "retrieved": [],
            "answer": {
                "query_id": kwargs.get("query_id", "adhoc"),
                "answer": "ok",
                "claims": [],
                "abstain": False,
                "abstain_reason": None,
                "confidence": 0.5,
                "schema_valid": True,
            },
            "schema_valid": True,
            "latency_ms": 1.0,
        }


def _client() -> TestClient:
    return TestClient(create_app(StubService()))


def test_health() -> None:
    response = _client().get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_ready() -> None:
    response = _client().get("/ready")
    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["configs"] == 2


def test_configs() -> None:
    response = _client().get("/configs")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["configs"]] == ["b6_redteam", "b4"]


def test_benchmark() -> None:
    response = _client().get("/benchmark")
    assert response.status_code == 200
    payload = response.json()
    assert [row["label"] for row in payload["benchmark"]] == [
        "B0",
        "B1",
        "B2",
        "B3",
        "B4 r2",
        "B5 r2",
        "B6",
    ]
    assert "Menjawab" in payload["note"]
    assert payload["provenance"]


def test_ask_schema() -> None:
    response = _client().post(
        "/ask",
        json={"question": "How long is the cake baked?", "config_id": "b6_redteam"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["schema_valid"] is True
    assert payload["answer"]["answer"] == "ok"


def test_ask_rejects_unknown_config() -> None:
    response = _client().post(
        "/ask",
        json={"question": "How long is the cake baked?", "config_id": "not-real"},
    )
    assert response.status_code == 400


def test_ask_rejects_empty_question() -> None:
    response = _client().post("/ask", json={"question": "", "config_id": "b6_redteam"})
    assert response.status_code == 422


class RunStubService(StubService):
    last_kwargs: dict[str, Any] = {}

    def get_run(self, run_id: str) -> dict[str, Any]:
        if run_id != "b4":
            raise KeyError(f"run not found: {run_id}")
        return {"run_id": "b4", "summary": {"overall": {"n": 50}}, "manifest": {}}

    def health_state(self) -> dict[str, Any]:
        return {"model_loaded": True, "index_loaded": False, "configs": 2}

    def ask(self, question: str, **kwargs: Any) -> dict[str, Any]:
        self.last_kwargs = dict(kwargs)
        return super().ask(question, **kwargs)


def _run_client() -> tuple[TestClient, RunStubService]:
    service = RunStubService()
    return TestClient(create_app(service)), service


def test_health_reports_loaded_flags() -> None:
    payload = _client().get("/health").json()
    assert payload["model_loaded"] is False
    assert payload["index_loaded"] is False
    client, _ = _run_client()
    payload = client.get("/health").json()
    assert payload["model_loaded"] is True
    assert payload["index_loaded"] is False


def test_run_detail() -> None:
    client, _ = _run_client()
    response = client.get("/runs/b4")
    assert response.status_code == 200
    assert response.json()["run_id"] == "b4"
    assert response.json()["summary"]["overall"]["n"] == 50


def test_run_detail_unknown_is_404() -> None:
    assert _client().get("/runs/not-real").status_code == 404


def test_ask_accepts_query_and_config_aliases() -> None:
    client, _ = _run_client()
    response = client.post(
        "/ask",
        json={"query": "How long is the cake baked?", "config": "b4"},
    )
    assert response.status_code == 200
    assert response.json()["answer"]["answer"] == "ok"


def test_ask_default_timeout_is_120_and_accepts_override() -> None:
    client, service = _run_client()
    response = client.post("/ask", json={"question": "hello", "config_id": "b4"})
    assert response.status_code == 200
    assert service.last_kwargs["timeout_s"] == 120.0
    response = client.post(
        "/ask",
        json={"question": "hello", "config_id": "b4", "timeout_s": 360},
    )
    assert response.status_code == 200
    assert service.last_kwargs["timeout_s"] == 360.0


def test_ask_passes_scope() -> None:
    client, service = _run_client()
    response = client.post(
        "/ask",
        json={"question": "hello", "config_id": "b4", "scope": "year:1796"},
    )
    assert response.status_code == 200
    assert service.last_kwargs["scope"] == "year:1796"
