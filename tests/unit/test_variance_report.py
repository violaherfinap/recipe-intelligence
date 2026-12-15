from __future__ import annotations

import json
from pathlib import Path

from tools.variance_report import build_payload, canonical_row, summarize_config


def _write_run(root: Path, name: str, *, schema: int, abstain: int) -> None:
    run = root / name
    run.mkdir(parents=True, exist_ok=True)
    summary = {
        "seed": int(name.rsplit("-s", 1)[1]),
        "overall": {
            "n": 20,
            "schema_valid": schema,
            "schema_valid_rate": schema / 20,
            "abstain": abstain,
            "abstain_rate": abstain / 20,
            "latency_ms": {"p50": 10.0, "p95": 20.0},
        },
    }
    (run / "summary.json").write_text(json.dumps(summary), encoding="utf-8")


def test_summarize_config_mean_std_and_range() -> None:
    seeds = {
        1: {"schema_valid_rate": 1.0, "abstain_rate": 0.5, "answered": 10, "p50_ms": 10, "p95_ms": 20},
        2: {"schema_valid_rate": 0.9, "abstain_rate": 0.6, "answered": 8, "p50_ms": 12, "p95_ms": 22},
        3: {"schema_valid_rate": 0.8, "abstain_rate": 0.7, "answered": 6, "p50_ms": 14, "p95_ms": 24},
    }
    result = summarize_config(seeds)
    metric = result["metrics"]["schema_valid_rate"]
    assert metric["mean"] == 0.9
    assert abs(metric["range"] - 0.2) < 1e-9
    assert metric["values"] == [1.0, 0.9, 0.8]
    assert result["metrics"]["answered"]["range"] == 4.0


def test_build_payload_reports_missing_seeds_and_determinism(tmp_path) -> None:
    runs = tmp_path / "variance"
    _write_run(runs, "b0-s1", schema=20, abstain=2)
    _write_run(runs, "b0-s2", schema=19, abstain=3)
    subset = tmp_path / "subset.txt"
    subset.write_text("q1\nq2\n", encoding="utf-8")
    final = tmp_path / "final-test50" / "b0"
    final.mkdir(parents=True)
    rows_subset = [
        {"query_id": "q1", "schema_valid": True, "answer": {"answer": "a"}, "retrieved": [{"passage_id": "p1"}]},
        {"query_id": "q2", "schema_valid": False, "answer": {"answer": "b"}, "retrieved": []},
    ]
    (runs / "b0-s1" / "results.jsonl").write_text(
        "\n".join(json.dumps(row) for row in rows_subset) + "\n", encoding="utf-8"
    )
    rows_full = [
        {"query_id": "q0", "schema_valid": True, "answer": {"answer": "z"}},
        *rows_subset,
    ]
    (final / "results.jsonl").write_text(
        "\n".join(json.dumps(row) for row in rows_full) + "\n", encoding="utf-8"
    )
    payload = build_payload(
        runs,
        configs=("b0",),
        seeds=(1, 2, 3),
        subset_file=subset,
        final_dir=tmp_path / "final-test50",
    )
    entry = payload["configs"]["b0"]
    assert entry["seeds_available"] == [1, 2]
    assert entry["missing_seeds"] == [3]
    check = entry["determinism_seed1"]
    assert check["checked"] is True
    assert check["matched"] == 2
    assert check["mismatched"] == []


def test_canonical_row_ignores_latency_and_trace() -> None:
    first = {
        "schema_valid": True,
        "answer": {"answer": "a"},
        "retrieved": [{"passage_id": "p1", "score": 1}],
        "latency_ms": 10.0,
    }
    second = {
        "schema_valid": True,
        "answer": {"answer": "a"},
        "retrieved": [{"passage_id": "p1", "score": 99}],
        "latency_ms": 999.0,
    }
    assert canonical_row(first) == canonical_row(second)
