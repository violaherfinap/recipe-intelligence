"""Lazy serving service shared by the API and Streamlit UI."""

from __future__ import annotations

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from pathlib import Path
from typing import Any

from recipe_qa.config import SystemConfig, load_system_config
from recipe_qa.generation.generate import AnswerGenerator
from recipe_qa.pipeline.common import run_query
from recipe_qa.retrieval.search import Retriever
from recipe_qa.verify.nli import NliVerifier

from .fallback import (
    add_warning,
    empty_retrieval_answer,
    fallback_answer,
    mark_adapter_error,
    schema_invalid_answer,
    timeout_answer,
)

CONFIG_ALLOWLIST: dict[str, str] = {
    "b0": "configs/b0.yaml",
    "b1": "configs/b1.yaml",
    "b2": "configs/b2.yaml",
    "b3": "configs/b3.yaml",
    "b4": "configs/b4.yaml",
    "b5": "configs/b5.yaml",
    "b5_final": "configs/b5_final.yaml",
    "b6": "configs/b6.yaml",
    "b6_redteam": "configs/b6_redteam.yaml",
    "b6_agent_off": "configs/b6_agent_off.yaml",
}
DEFAULT_CONFIG_ID = "b6_redteam"


class ServingService:
    """Build heavy pipeline objects once and reuse them across requests."""

    def __init__(
        self,
        *,
        config_dir: Path | str = "configs",
        runner: Callable[..., dict] | None = None,
        retriever_factory: Callable[..., Any] | None = None,
        generator_factory: Callable[..., Any] | None = None,
        verifier_factory: Callable[..., Any] | None = None,
    ) -> None:
        self.config_dir = Path(config_dir)
        self._runner = runner or run_query
        self._retriever_factory = retriever_factory or Retriever
        self._generator_factory = generator_factory or AnswerGenerator
        self._verifier_factory = verifier_factory or NliVerifier
        self._configs: dict[str, SystemConfig] = {}
        self._retrievers: dict[tuple, Any] = {}
        self._generators: dict[tuple, Any] = {}
        self._verifiers: dict[str, Any] = {}

    @property
    def config_ids(self) -> tuple[str, ...]:
        return tuple(CONFIG_ALLOWLIST)

    def list_configs(self) -> list[dict[str, Any]]:
        items = []
        for config_id in CONFIG_ALLOWLIST:
            try:
                config = self.load_config(config_id)
            except Exception:
                continue
            items.append(
                {
                    "id": config.id,
                    "parent": config.parent,
                    "adapter": config.model.adapter,
                    "agent": config.agent.enabled,
                    "retrieval": {
                        "mode": config.retrieval.mode,
                        "chunking": config.retrieval.chunking,
                        "rerank": config.retrieval.rerank,
                        "final_k": config.retrieval.final_k,
                    },
                    "verification": {
                        "enabled": config.verification.enabled,
                        "nli_model": config.verification.nli_model,
                    },
                    "abstain": {
                        "enabled": config.abstain.enabled,
                        "sufficiency": config.abstain.sufficiency,
                    },
                    "budget": {"context_tokens": config.budget.context_tokens},
                    "security": {
                        "sanitize_evidence": config.security.sanitize_evidence,
                        "redact_pii": config.security.redact_pii,
                    },
                }
            )
        return items

    def load_config(self, config_id: str) -> SystemConfig:
        if config_id not in CONFIG_ALLOWLIST:
            raise KeyError(f"unknown config: {config_id}")
        if config_id not in self._configs:
            path = self.config_dir / Path(CONFIG_ALLOWLIST[config_id]).name
            self._configs[config_id] = load_system_config(path)
        return self._configs[config_id]

    def _retriever(self, config: SystemConfig):
        if config.retrieval.mode == "none":
            return None
        key = (
            config.retrieval.mode,
            config.retrieval.chunking,
            config.retrieval.index_dir,
            config.retrieval.passages,
            config.retrieval.model_name,
            config.retrieval.reranker_model,
            config.retrieval.final_k,
            config.retrieval.filters,
        )
        if key not in self._retrievers:
            self._retrievers[key] = self._retriever_factory(config.retrieval)
        return self._retrievers[key]

    def _generator(self, config: SystemConfig):
        key = (
            config.model.name,
            config.model.dtype,
            config.model.adapter,
            config.model.max_new_tokens,
            config.model.temperature,
            config.model.top_p,
            config.model.repetition_penalty,
            config.model.seed,
        )
        if key not in self._generators:
            self._generators[key] = self._generator_factory(config.model)
        return self._generators[key]

    def _verifier(self, config: SystemConfig):
        if not config.verification.enabled:
            return None
        key = config.verification.nli_model
        if key not in self._verifiers:
            self._verifiers[key] = self._verifier_factory(key)
        return self._verifiers[key]

    def ask(
        self,
        question: str,
        *,
        config_id: str = DEFAULT_CONFIG_ID,
        query_id: str = "adhoc",
        as_of: int | None = None,
        filters: dict[str, Any] | None = None,
        timeout_s: float = 360.0,
    ) -> dict:
        question = question.strip()
        if not question:
            return fallback_answer(
                query_id,
                trigger="empty_question",
                reason="not_specified",
                message="Question must not be empty.",
                question=question,
            )

        try:
            config = self.load_config(config_id)
        except KeyError as exc:
            return fallback_answer(
                query_id,
                trigger="unknown_config",
                reason="not_specified",
                message=str(exc),
                question=question,
            )

        adapter_error: str | None = None
        try:
            generator = self._generator(config)
        except Exception as exc:
            if not config.model.adapter:
                return fallback_answer(
                    query_id,
                    trigger="generator_error",
                    reason="format_error",
                    message=str(exc),
                    question=question,
                )
            adapter_error = str(exc)
            base_model = config.model.model_copy(update={"adapter": None})
            config = config.model_copy(update={"model": base_model})
            try:
                generator = self._generator(config)
            except Exception as base_exc:
                return fallback_answer(
                    query_id,
                    trigger="generator_error",
                    reason="format_error",
                    message=str(base_exc),
                    question=question,
                )

        try:
            retriever = self._retriever(config)
        except Exception as exc:
            return fallback_answer(
                query_id,
                trigger="retriever_error",
                reason="format_error",
                message=str(exc),
                question=question,
            )
        try:
            verifier = self._verifier(config)
        except Exception as exc:
            return fallback_answer(
                query_id,
                trigger="verifier_error",
                reason="format_error",
                message=str(exc),
                question=question,
            )
        query_row: dict[str, Any] = {
            "query_id": query_id,
            "text": question,
            "as_of": as_of,
            "filter": filters or {},
        }

        def execute() -> dict:
            return self._runner(
                config,
                query_row,
                retriever=retriever,
                generator=generator,
                verifier=verifier,
            )

        executor = ThreadPoolExecutor(max_workers=1)
        future = executor.submit(execute)
        try:
            result = future.result(timeout=timeout_s)
        except FutureTimeoutError:
            future.cancel()
            executor.shutdown(wait=False, cancel_futures=True)
            return timeout_answer(query_id, timeout_s, question=question)
        except Exception as exc:
            executor.shutdown(wait=False, cancel_futures=True)
            return fallback_answer(
                query_id,
                trigger="pipeline_error",
                reason="format_error",
                message=str(exc),
                question=question,
            )
        else:
            executor.shutdown(wait=False)

        if result.get("answer") is None:
            result = schema_invalid_answer(
                query_id,
                "Pipeline returned no answer payload.",
                question=question,
                retrieved=result.get("retrieved") or [],
                agent=result.get("agent"),
            )
        elif not result.get("schema_valid", False):
            result = schema_invalid_answer(
                query_id,
                f"Schema remains invalid after repair (raw: {result.get('raw_output')!r}).",
                question=question,
                retrieved=result.get("retrieved") or [],
                agent=result.get("agent"),
            )
        elif (
            config.retrieval.mode != "none"
            and result.get("retrieved") == []
            and not (result.get("answer") or {}).get("abstain")
        ):
            # The pipeline normally abstains on no hits, but keep the serving
            # layer defensive when a runner returns an unsupported answer.
            result = empty_retrieval_answer(query_id, question=question)

        if adapter_error:
            result = mark_adapter_error(result, adapter_error)

        trace = (result.get("agent") or {}).get("trace") or []
        failed_tools = [
            event
            for event in trace
            if event.get("event") == "tool" and not event.get("ok")
        ]
        if failed_tools:
            result = add_warning(
                result,
                f"{len(failed_tools)} tool call(s) failed; continuing without tool evidence.",
            )

        return result
