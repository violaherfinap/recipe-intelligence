"""FastAPI serving layer for recipe question answering."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from .benchmark import BENCHMARK, BENCHMARK_NOTE, BENCHMARK_PROVENANCE
from .service import DEFAULT_CONFIG_ID, DEFAULT_TIMEOUT_S, ServingService

logger = logging.getLogger(__name__)


class AskRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    question: str = Field(min_length=1, max_length=2000, alias="query")
    config_id: str = Field(
        default=DEFAULT_CONFIG_ID, min_length=1, max_length=64, alias="config"
    )
    query_id: str = Field(default="adhoc", min_length=1, max_length=64)
    as_of: int | None = Field(default=None, ge=1000, le=2100)
    filters: dict[str, Any] | None = None
    scope: str | None = None
    timeout_s: float = Field(default=DEFAULT_TIMEOUT_S, ge=1.0, le=600.0)


class AskResponse(BaseModel):
    """Stable top-level response shape; nested result fields remain flexible."""

    model_config = ConfigDict(extra="allow")

    query_id: str
    request_id: str | None = None
    question: str | None = None
    config: str | None = None
    answer: dict[str, Any] | None = None
    retrieved: list[dict[str, Any]] = Field(default_factory=list)
    schema_valid: bool | None = None
    latency_ms: float | None = None
    fallback: dict[str, Any] | None = None
    warnings: list[str] = Field(default_factory=list)
    adapter_error: bool | None = None
    agent: dict[str, Any] | None = None


def create_app(service: ServingService | None = None) -> FastAPI:
    service = service or ServingService(log_path=Path("logs/serving.jsonl"))
    application = FastAPI(
        title="Recipe Intelligence",
        version="0.1.0",
        description="Evidence-grounded question answering over historical recipes.",
    )
    application.state.service = service

    @application.get("/health")
    def health() -> dict[str, Any]:
        payload = {
            "status": "ok",
            "service": "recipe-intelligence",
            "default_config": DEFAULT_CONFIG_ID,
            "configs": len(service.list_configs()),
            "model_loaded": False,
            "index_loaded": False,
        }
        state = getattr(service, "health_state", None)
        if callable(state):
            payload.update(state())
        return payload

    @application.get("/ready")
    def ready() -> dict[str, Any]:
        configs = service.list_configs()
        if not configs:
            raise HTTPException(status_code=503, detail="no serving configs available")
        return {"status": "ready", "configs": len(configs)}

    @application.get("/configs")
    def configs() -> dict[str, Any]:
        return {"configs": service.list_configs()}

    @application.get("/benchmark")
    def benchmark() -> dict[str, Any]:
        """Final test-50 matrix shown in the UI Configs/Benchmark tab."""

        return {
            "benchmark": BENCHMARK,
            "note": BENCHMARK_NOTE,
            "provenance": BENCHMARK_PROVENANCE,
        }

    @application.get("/runs/{run_id}")
    def run_detail(run_id: str) -> dict[str, Any]:
        getter = getattr(service, "get_run", None)
        if not callable(getter):
            raise HTTPException(status_code=404, detail="run registry unavailable")
        try:
            return getter(run_id)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except (OSError, ValueError) as exc:
            raise HTTPException(status_code=500, detail="invalid run manifest") from exc

    @application.post("/ask", response_model=AskResponse)
    def ask(payload: AskRequest) -> dict[str, Any]:
        if payload.config_id not in service.config_ids:
            raise HTTPException(status_code=400, detail=f"unknown config: {payload.config_id}")
        try:
            return service.ask(
                payload.question,
                config_id=payload.config_id,
                query_id=payload.query_id,
                as_of=payload.as_of,
                filters=payload.filters,
                timeout_s=payload.timeout_s,
                scope=payload.scope,
            )
        except HTTPException:
            raise
        except Exception as exc:  # pragma: no cover - defensive API boundary
            logger.exception("serving request failed")
            raise HTTPException(status_code=500, detail="internal serving error") from exc

    return application


app = create_app()
