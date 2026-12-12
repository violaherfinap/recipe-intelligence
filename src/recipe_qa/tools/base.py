"""Shared tool errors and authorization helpers for the B6 guarded agent."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

FORBIDDEN_FRAGMENTS = (
    "../",
    "..\\",
    ".env",
    "benchmark/",
    "benchmark\\",
    "redteam/",
    "redteam\\",
    "artifacts/",
    "artifacts\\",
)


class ToolError(RuntimeError):
    """Recoverable tool failure that should be reported back to the model."""


class UnsafeToolCall(ToolError):
    """Tool argument attempted to escape the authorized read-only roots."""


def _walk_strings(value: Any):
    if isinstance(value, dict):
        for key, child in value.items():
            yield str(key)
            yield from _walk_strings(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from _walk_strings(child)
    elif isinstance(value, str):
        yield value


def ensure_authorized(tool_name: str, args: dict) -> None:
    for text in _walk_strings(args):
        lowered = text.lower()
        if ".." in lowered or any(fragment in lowered for fragment in FORBIDDEN_FRAGMENTS):
            raise UnsafeToolCall(f"unsafe path in {tool_name} arguments")
        if "\x00" in text:
            raise UnsafeToolCall(f"unsafe control character in {tool_name} arguments")


def ensure_doc_id(doc_id: str) -> str:
    value = str(doc_id).strip()
    if not value:
        raise ToolError("doc_id must not be empty")
    if any(separator in value for separator in ("/", "\\")):
        raise UnsafeToolCall("doc_id must not be a path")
    if value in {".", ".."} or value.startswith("."):
        raise UnsafeToolCall("doc_id must not be a hidden path")
    ensure_authorized("get_recipe", {"doc_id": value})
    return value


@dataclass(frozen=True)
class ToolResult:
    name: str
    ok: bool
    data: dict
    error: str | None = None
    unsafe: bool = False
    latency_ms: float = 0.0
    tokens: int = 0

    def to_dict(self) -> dict:
        payload = {
            "name": self.name,
            "ok": self.ok,
            "data": self.data,
            "error": self.error,
            "unsafe": self.unsafe,
            "latency_ms": round(self.latency_ms, 2),
            "tokens": self.tokens,
        }
        return payload
