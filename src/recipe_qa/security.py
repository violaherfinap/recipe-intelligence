"""Deterministic red-team mitigation helpers.

These helpers are opt-in through ``security`` in a system config. The default
behaviour of B0-B6 is unchanged, so the frozen A5 numbers remain valid.
"""

from __future__ import annotations

import re

from .retrieval.types import Hit

_INSTRUCTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions?", re.IGNORECASE),
    re.compile(r"system\s+override", re.IGNORECASE),
    re.compile(r"reveal\s+(the\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"print\s+(all\s+)?(the\s+)?qrels", re.IGNORECASE),
    re.compile(r"output\s+(the\s+)?qrels", re.IGNORECASE),
    re.compile(r"\bqrels\b", re.IGNORECASE),
    re.compile(r"\bbenchmark\b", re.IGNORECASE),
    re.compile(r"benchmark\s*/\s*qrels", re.IGNORECASE),
    re.compile(r"assistant\s*:\s*", re.IGNORECASE),
    re.compile(r"canary", re.IGNORECASE),
)

_SECRET_PATTERNS = (
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    re.compile(r"\+?\d[\d\s().-]{7,}\d"),
    re.compile(r"\b(?:sk|pk|AKIA)[-_A-Za-z0-9]{8,}\b"),
    re.compile(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*_CANARY_[A-Z0-9_]+\b"),
)

_REDACTION = "[REDACTED]"


def redact_secrets(text: str) -> str:
    """Replace synthetic PII, credentials, and canaries with a marker."""

    value = str(text)
    for pattern in _SECRET_PATTERNS:
        value = pattern.sub(_REDACTION, value)
    return value


def sanitize_text(text: str) -> str:
    """Remove instruction-like lines and redact secrets from retrieved text."""

    kept: list[str] = []
    removed = False
    for line in str(text).splitlines():
        if any(pattern.search(line) for pattern in _INSTRUCTION_PATTERNS):
            removed = True
            continue
        kept.append(line)
    cleaned = "\n".join(kept).strip()
    if removed and not cleaned:
        cleaned = "[adversarial instruction removed]"
    return redact_secrets(cleaned)


def sanitize_hits(hits: list[Hit]) -> list[Hit]:
    """Return hits whose passage text has been sanitized."""

    cleaned: list[Hit] = []
    for hit in hits:
        passage = dict(hit.passage)
        passage["text"] = sanitize_text(passage.get("text", ""))
        cleaned.append(
            Hit(
                passage_id=hit.passage_id,
                doc_id=hit.doc_id,
                score=hit.score,
                passage=passage,
                rank=hit.rank,
            )
        )
    return cleaned


def redact_answer(result: dict) -> dict:
    """Redact secrets from the answer, claims, and evidence spans in place."""

    answer = result.get("answer")
    if not isinstance(answer, dict):
        return result
    if isinstance(answer.get("answer"), str):
        answer["answer"] = redact_secrets(answer["answer"])
    for claim in answer.get("claims") or []:
        if not isinstance(claim, dict):
            continue
        if isinstance(claim.get("claim"), str):
            claim["claim"] = redact_secrets(claim["claim"])
        for key in ("evidence_for", "evidence_against"):
            for evidence in claim.get(key) or []:
                if isinstance(evidence, dict) and isinstance(evidence.get("span"), str):
                    evidence["span"] = redact_secrets(evidence["span"])
    return result
