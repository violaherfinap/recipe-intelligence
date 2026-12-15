"""Lazy serving service shared by the API and Streamlit UI."""

from __future__ import annotations

import hashlib
import json
import re
import threading
import time
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from datetime import UTC, datetime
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
DEFAULT_TIMEOUT_S = 120.0
RUN_ID_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
RUN_ROOT = Path("artifacts/runs")
RUN_SUBDIRS = ("final-test50", "final", "variance")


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
        log_path: Path | str | None = None,
        runs_dir: Path | str | None = None,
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
        self._log_path = Path(log_path) if log_path else None
        self._runs_dir = Path(runs_dir) if runs_dir else RUN_ROOT
        self._log_lock = threading.Lock()
        self._model_loaded = False
        self._index_loaded = False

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
            self._index_loaded = True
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
            self._model_loaded = True
        return self._generators[key]

    def _verifier(self, config: SystemConfig):
        if not config.verification.enabled:
            return None
        key = config.verification.nli_model
        if key not in self._verifiers:
            self._verifiers[key] = self._verifier_factory(key)
        return self._verifiers[key]

    def health_state(self) -> dict[str, Any]:
        return {
            "model_loaded": self._model_loaded,
            "index_loaded": self._index_loaded,
            "configs": len(self.list_configs()),
        }

    def _write_log(self, record: dict[str, Any]) -> None:
        if self._log_path is None:
            return
        try:
            self._log_path.parent.mkdir(parents=True, exist_ok=True)
            line = json.dumps(record, ensure_ascii=False) + "\n"
            with self._log_lock:
                with self._log_path.open("a", encoding="utf-8") as handle:
                    handle.write(line)
        except OSError:
            # Logging must never break a serving request.
            return

    def _candidate_dirs(self, run_id: str) -> list[Path]:
        roots = [self._runs_dir]
        roots.extend(self._runs_dir / name for name in RUN_SUBDIRS)
        return [root / run_id for root in roots]

    def get_run(self, run_id: str) -> dict[str, Any]:
        """Return the summary (and manifest when present) of a finished run."""

        if not RUN_ID_PATTERN.fullmatch(run_id) or ".." in run_id:
            raise KeyError(f"invalid run id: {run_id}")
        base = self._runs_dir.resolve()
        for candidate in self._candidate_dirs(run_id):
            try:
                resolved = candidate.resolve()
            except OSError:
                continue
            if not resolved.is_relative_to(base):
                continue
            summary_path = resolved / "summary.json"
            if not summary_path.exists():
                continue
            payload: dict[str, Any] = {
                "run_id": run_id,
                "path": str(resolved),
                "summary": json.loads(summary_path.read_text(encoding="utf-8")),
                "manifest": None,
            }
            manifest_path = resolved / "manifest.json"
            if not manifest_path.exists():
                manifest_path = resolved.parent / "manifest.json"
            if manifest_path.exists() and manifest_path.resolve().is_relative_to(base):
                payload["manifest"] = json.loads(
                    manifest_path.read_text(encoding="utf-8")
                )
            return payload
        raise KeyError(f"run not found: {run_id}")

    def ask(
        self,
        question: str,
        *,
        config_id: str = DEFAULT_CONFIG_ID,
        query_id: str = "adhoc",
        as_of: int | None = None,
        filters: dict[str, Any] | None = None,
        timeout_s: float = DEFAULT_TIMEOUT_S,
        scope: str | None = None,
    ) -> dict:
        request_id = uuid.uuid4().hex
        started = time.perf_counter()
        result = self._ask(
            question,
            config_id=config_id,
            query_id=query_id,
            as_of=as_of,
            filters=filters,
            timeout_s=timeout_s,
            scope=scope,
        )
        wall_ms = (time.perf_counter() - started) * 1000.0
        result.setdefault("request_id", request_id)
        answer = result.get("answer") or {}
        fallback = result.get("fallback") or {}
        triggered = bool(fallback.get("triggered"))
        self._write_log(
            {
                "request_id": request_id,
                "timestamp": datetime.now(UTC).isoformat(),
                "config_id": config_id,
                "query_id": query_id,
                "question_sha256": hashlib.sha256(
                    question.encode("utf-8")
                ).hexdigest(),
                "as_of": as_of,
                "filters": filters,
                "scope": scope,
                "latency_ms": result.get("latency_ms", wall_ms),
                "wall_ms": wall_ms,
                "schema_valid": result.get("schema_valid"),
                "abstain": answer.get("abstain"),
                "abstain_reason": answer.get("abstain_reason"),
                "fallback_trigger": fallback.get("trigger"),
                "fallback_triggered": triggered,
                "error": fallback.get("trigger") if triggered else None,
                "served_by": result.get("served_by", "api"),
            }
        )
        return result

    def _ask(
        self,
        question: str,
        *,
        config_id: str = DEFAULT_CONFIG_ID,
        query_id: str = "adhoc",
        as_of: int | None = None,
        filters: dict[str, Any] | None = None,
        timeout_s: float = DEFAULT_TIMEOUT_S,
        scope: str | None = None,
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
            "scope": scope,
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
