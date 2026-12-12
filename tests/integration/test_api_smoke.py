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
