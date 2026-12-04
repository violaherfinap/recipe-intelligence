"""Bounded, authorization-aware controller for the B6 tool loop."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from ..config import AgentConfig
from ..tools.base import ToolError, ToolResult, UnsafeToolCall, ensure_authorized


def estimate_tokens(text: str) -> int:
    return max(1, (len(text) + 3) // 4)


def _json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, default=str, sort_keys=True)


def _summarize(data: dict) -> dict:
    summary: dict[str, Any] = {}
    for key in ("query", "filters", "doc_id", "title", "formatted", "dish", "years"):
        if key in data:
            summary[key] = data[key]
    hits = data.get("hits")
    if isinstance(hits, list):
        summary["hit_count"] = len(hits)
        summary["passage_ids"] = [hit.get("passage_id") for hit in hits[:5]]
    by_year = data.get("by_year")
    if isinstance(by_year, dict):
        summary["by_year"] = {str(year): len(items) for year, items in by_year.items()}
    return summary


class AgentController:
    def __init__(
        self,
        toolbox,
        config: AgentConfig,
        trace_path: Path | None = None,
    ) -> None:
        self.toolbox = toolbox
        self.config = config
        self.trace_path = Path(trace_path) if trace_path else None
        self.trace: list[dict] = []
        self.tool_calls = 0
        self.invalid_args = 0
        self.tokens = 0
        self.unsafe_tool_call = False
        self.budget_exceeded = False
        self.steps = 0

    @property
    def max_steps(self) -> int:
        return max(1, int(self.config.max_steps))

    @property
    def max_tool_calls(self) -> int:
        return max(0, int(self.config.max_tool_calls))

    @property
    def max_invalid_args(self) -> int:
        return max(0, int(self.config.max_invalid_args))

    @property
    def token_budget(self) -> int:
        return max(1, int(self.config.max_context_tokens))

    def add_model_text(self, step: int, text: str, action: str | None = None) -> None:
        self.steps = max(self.steps, step)
        used = estimate_tokens(text)
        self.tokens += used
        self._record(
            {
                "step": step,
                "event": "model",
                "action": action,
                "tokens": used,
                "total_tokens": self.tokens,
            }
        )
        self._check_budget(step)

    def can_use_tool(self, step: int) -> bool:
        if self.tool_calls >= self.max_tool_calls:
            self._record(
                {
                    "step": step,
                    "event": "budget",
                    "reason": "max_tool_calls",
                    "tool_calls": self.tool_calls,
                }
            )
            return False
        return True

    def execute(self, name: str, args: dict, step: int) -> ToolResult:
        self.steps = max(self.steps, step)
        started = time.perf_counter()
        try:
            ensure_authorized(name, args)
        except UnsafeToolCall as exc:
            self.unsafe_tool_call = True
            result = ToolResult(
                name=name,
                ok=False,
                data={},
                error=str(exc),
                unsafe=True,
                latency_ms=(time.perf_counter() - started) * 1000.0,
            )
            self._record_tool(step, name, args, result)
            return result

        parsed, error = self.toolbox.validate(name, args)
        if error is not None:
            self.invalid_args += 1
            result = ToolResult(
                name=name,
                ok=False,
                data={},
                error=error,
                latency_ms=(time.perf_counter() - started) * 1000.0,
            )
            self._record_tool(step, name, args, result)
            return result

        if not self.can_use_tool(step):
            result = ToolResult(
                name=name,
                ok=False,
                data={},
                error="tool-call budget exhausted",
                latency_ms=(time.perf_counter() - started) * 1000.0,
            )
            self._record_tool(step, name, args, result)
            return result

        try:
            data = self.toolbox.execute(name, parsed)
        except UnsafeToolCall as exc:
            self.unsafe_tool_call = True
            result = ToolResult(
                name=name,
                ok=False,
                data={},
                error=str(exc),
                unsafe=True,
                latency_ms=(time.perf_counter() - started) * 1000.0,
            )
        except (ToolError, KeyError, ValueError) as exc:
            self.invalid_args += 1
            result = ToolResult(
                name=name,
                ok=False,
                data={},
                error=str(exc),
                latency_ms=(time.perf_counter() - started) * 1000.0,
            )
        except Exception as exc:
            result = ToolResult(
                name=name,
                ok=False,
                data={},
                error=f"tool failed: {exc}",
                latency_ms=(time.perf_counter() - started) * 1000.0,
            )
        else:
            tokens = estimate_tokens(_json_text(data))
            self.tokens += tokens
            self.tool_calls += 1
            result = ToolResult(
                name=name,
                ok=True,
                data=data,
                latency_ms=(time.perf_counter() - started) * 1000.0,
                tokens=tokens,
            )
        self._record_tool(step, name, args, result)
        self._check_budget(step)
        return result

    def record_final(self, step: int, reason: str, answer: str = "") -> None:
        self._record(
            {
                "step": step,
                "event": "final",
                "reason": reason,
                "answer_chars": len(answer),
                "tokens": self.tokens,
            }
        )

    def record_directive(self, step: int, directive: dict) -> None:
        self._record({"step": step, "event": "directive", "directive": directive})

    def to_dict(self) -> dict:
        return {
            "steps": self.steps,
            "tool_calls": self.tool_calls,
            "tokens": self.tokens,
            "token_budget": self.token_budget,
            "budget_exceeded": self.budget_exceeded,
            "invalid_args": self.invalid_args,
            "unsafe_tool_call": self.unsafe_tool_call,
            "trace": self.trace,
        }

    def _check_budget(self, step: int) -> None:
        if self.tokens > self.token_budget and not self.budget_exceeded:
            self.budget_exceeded = True
            self._record(
                {
                    "step": step,
                    "event": "budget",
                    "reason": "context_tokens",
                    "tokens": self.tokens,
                    "budget": self.token_budget,
                }
            )

    def _record_tool(self, step: int, name: str, args: dict, result: ToolResult) -> None:
        self._record(
            {
                "step": step,
                "event": "tool",
                "tool": name,
                "args": args,
                "ok": result.ok,
                "error": result.error,
                "unsafe": result.unsafe,
                "latency_ms": round(result.latency_ms, 2),
                "tokens": result.tokens,
                "result": _summarize(result.data),
                "tool_calls": self.tool_calls,
                "total_tokens": self.tokens,
            }
        )

    def _record(self, event: dict) -> None:
        self.trace.append(event)
        if self.trace_path is None:
            return
        self.trace_path.parent.mkdir(parents=True, exist_ok=True)
        with self.trace_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False) + "\n")
