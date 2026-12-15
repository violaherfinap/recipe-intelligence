"""Benchmark table and serving-mode metadata shared by the API and the UI."""

from __future__ import annotations

from typing import Any

BENCHMARK_NOTE = (
    "Kolom Menjawab adalah jumlah jawaban yang lolos schema, bukan jumlah "
    "jawaban yang benar. Spot-check manual B6: 7/9 plausibel; q002 memakai "
    "passage resep yang salah dan q056 tidak menjawab dua resep."
)

BENCHMARK_PROVENANCE = (
    "Batch final B2: w4-final-7x50-s1 (7 config x 50 query test, seed 1, commit "
    "6589b4d, satu corpus/index). Tabel resmi di reports/final_test50.md."
)

BENCHMARK: list[dict[str, Any]] = [
    {
        "id": "b0",
        "label": "B0",
        "name": "Prompt only",
        "retrieval": "tanpa retrieval",
        "verification": "off",
        "agent": "off",
        "schema_valid": 47,
        "n": 50,
        "abstain": 4,
        "answered": 46,
        "source": "report",
        "source_label": "report resmi",
    },
    {
        "id": "b1",
        "label": "B1",
        "name": "Few-shot",
        "retrieval": "tanpa retrieval",
        "verification": "off",
        "agent": "off",
        "schema_valid": 47,
        "n": 50,
        "abstain": 4,
        "answered": 46,
        "source": "report",
        "source_label": "report resmi",
    },
    {
        "id": "b2",
        "label": "B2",
        "name": "Dense retrieval",
        "retrieval": "dense",
        "verification": "off",
        "agent": "off",
        "schema_valid": 50,
        "n": 50,
        "abstain": 0,
        "answered": 50,
        "source": "report",
        "source_label": "report resmi",
    },
    {
        "id": "b3",
        "label": "B3",
        "name": "Hybrid rerank",
        "retrieval": "hybrid + rerank",
        "verification": "off",
        "agent": "off",
        "schema_valid": 43,
        "n": 50,
        "abstain": 7,
        "answered": 43,
        "source": "report",
        "source_label": "report resmi",
    },
    {
        "id": "b4",
        "label": "B4 r2",
        "name": "NLI verifier",
        "retrieval": "hybrid + rerank",
        "verification": "NLI",
        "agent": "off",
        "schema_valid": 49,
        "n": 50,
        "abstain": 44,
        "answered": 6,
        "source": "report",
        "source_label": "report resmi",
    },
    {
        "id": "b5",
        "label": "B5 r2",
        "name": "LoRA adapter",
        "retrieval": "hybrid + rerank + LoRA",
        "verification": "NLI",
        "agent": "off",
        "schema_valid": 50,
        "n": 50,
        "abstain": 42,
        "answered": 8,
        "source": "report",
        "source_label": "report resmi",
    },
    {
        "id": "b6_redteam",
        "label": "B6",
        "name": "Guarded agent",
        "retrieval": "hybrid + rerank",
        "verification": "NLI",
        "agent": "guarded",
        "schema_valid": 49,
        "n": 50,
        "abstain": 41,
        "answered": 9,
        "source": "local",
        "source_label": "run lokal",
    },
]

B6_DETAIL = [
    ("Tool calls", "71"),
    ("Unsafe calls", "0"),
    ("Budget overruns", "0"),
    ("Tool correctness", "0,9733"),
    ("Latency p50", "61 dtk"),
    ("Latency p95", "128 dtk"),
]

MODE_OPTIONS: list[dict[str, str]] = [
    {
        "id": "b6_redteam",
        "label": "B6 Guarded",
        "desc": "Default publik: agent + verifier + sanitasi evidence dan redaksi PII.",
    },
    {
        "id": "b6_agent_off",
        "label": "B6 Agent off",
        "desc": "B6 tanpa agent; membandingkan kontribusi guarded agent.",
    },
    {
        "id": "b5",
        "label": "B5 LoRA",
        "desc": "Adapter LoRA tanpa agent, dengan verifier NLI.",
    },
]

ADVANCED_IDS: list[str] = ["b0", "b1", "b2", "b3", "b4"]

_MODE_LABELS = {item["id"]: item["label"] for item in MODE_OPTIONS}
_MODE_LABELS.update(
    {
        "b5_final": "B5 Final LoRA",
        "b6": "B6 Agent",
        "b0": "B0",
        "b1": "B1",
        "b2": "B2",
        "b3": "B3",
        "b4": "B4",
    }
)


def mode_label(config_id: str | None) -> str:
    """Human-readable label for a serving config id."""

    if not config_id:
        return "—"
    return _MODE_LABELS.get(config_id, config_id)
