"""FastAPI serving layer for recipe question answering."""

from __future__ import annotations

import logging
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from .benchmark import BENCHMARK, BENCHMARK_NOTE, BENCHMARK_PROVENANCE
from .service import DEFAULT_CONFIG_ID, ServingService

logger = logging.getLogger(__name__)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    config_id: str = Field(default=DEFAULT_CONFIG_ID, min_length=1, max_length=64)
    query_id: str = Field(default="adhoc", min_length=1, max_length=64)
    as_of: int | None = Field(default=None, ge=1000, le=2100)
    filters: dict[str, Any] | None = None
    timeout_s: float = Field(default=360.0, ge=1.0, le=600.0)


class AskResponse(BaseModel):
    """Stable top-level response shape; nested result fields remain flexible."""

    model_config = ConfigDict(extra="allow")

    query_id: str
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
    service = service or ServingService()
    application = FastAPI(
        title="Recipe Intelligence",
        version="0.1.0",
        description="Evidence-grounded question answering over historical recipes.",
    )
    application.state.service = service

    @application.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "service": "recipe-intelligence",
            "default_config": DEFAULT_CONFIG_ID,
            "configs": len(service.list_configs()),
        }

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
            )
        except HTTPException:
            raise
        except Exception as exc:  # pragma: no cover - defensive API boundary
            logger.exception("serving request failed")
            raise HTTPException(status_code=500, detail="internal serving error") from exc

    return application


app = create_app()
