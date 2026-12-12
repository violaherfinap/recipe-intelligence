"""A7: compare the effective agent context budget (2k vs 6k) on dev."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from recipe_qa.config import load_system_config
from recipe_qa.corpus.build import read_jsonl
from recipe_qa.generation.generate import AnswerGenerator
from recipe_qa.pipeline.common import run_query
from recipe_qa.retrieval.search import Retriever


def _sha256(path: Path) -> str | None:
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _git_head() -> str | None:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[int(round(fraction * (len(ordered) - 1)))]


def _is_no_evidence(row: dict) -> bool:
    return row.get("slice") == "no-evidence"


def _success(row: dict, result: dict) -> bool:
    answer = result.get("answer") or {}
    abstained = bool(answer.get("abstain"))
    if _is_no_evidence(row):
        return bool(result.get("schema_valid")) and abstained
    return bool(result.get("schema_valid")) and not abstained and bool(answer.get("answer"))


def _metrics(rows: list[tuple[dict, dict]]) -> dict:
    agents = [result.get("agent") or {} for _, result in rows]
    latencies = [float(result.get("latency_ms") or 0.0) for _, result in rows]
    tokens = [int(agent.get("tokens") or 0) for agent in agents]
    return {
        "n": len(rows),
        "schema_valid_rate": (
            sum(1 for _, result in rows if result.get("schema_valid")) / len(rows)
        ),
        "end_task_success_rate": (
            sum(1 for row, result in rows if _success(row, result)) / len(rows)
        ),
        "abstain_rate": (
            sum(1 for _, result in rows if (result.get("answer") or {}).get("abstain"))
            / len(rows)
        ),
        "mean_tool_calls": sum(int(agent.get("tool_calls") or 0) for agent in agents)
        / len(agents),
        "mean_tokens": sum(tokens) / len(tokens),
        "p95_tokens": percentile([float(token) for token in tokens], 0.95),
        "budget_overruns": sum(1 for agent in agents if agent.get("budget_overrun")),
        "mean_tool_correctness": sum(
            float(agent.get("tool_correctness") or 0.0) for agent in agents
        )
        / len(agents),
        "latency_p50_ms": percentile(latencies, 0.50),
        "latency_p95_ms": percentile(latencies, 0.95),
    }


def _fmt(value) -> str:
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def _run_config(config, rows: list[dict], retriever, generator, verifier, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.jsonl"
    results_path.unlink(missing_ok=True)
    results: list[tuple[dict, dict]] = []
    for index, row in enumerate(rows, start=1):
        result = run_query(
            config,
            row,
            retriever=retriever,
            generator=generator,
            verifier=verifier,
        )
        results.append((row, result))
        with results_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(result, ensure_ascii=False) + "\n")
        print(
            f"{config.id} {index}/{len(rows)} {row['query_id']} "
            f"tokens={(result.get('agent') or {}).get('tokens')} "
            f"latency_ms={result.get('latency_ms')}",
            flush=True,
        )
    summary = {"config": config.id, **_metrics(results)}
    (out_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="A7 context budget comparison.")
    parser.add_argument("--config-2k", type=Path, default=Path("configs/a7_ctx2k.yaml"))
    parser.add_argument("--config-6k", type=Path, default=Path("configs/a7_ctx6k.yaml"))
    parser.add_argument("--queries", type=Path, default=Path("benchmark/queries_train.jsonl"))
    parser.add_argument(
        "--query-ids-file", type=Path, default=Path("redteam/a7_query_ids.txt")
    )
    parser.add_argument("--out-dir", type=Path, default=Path("artifacts/runs/a7"))
    parser.add_argument("--report", type=Path, default=Path("reports/a7_dev.md"))
    parser.add_argument("--no-generate", action="store_true")
    args = parser.parse_args(argv)

    wanted = [
        line.strip()
        for line in args.query_ids_file.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    by_id = {row["query_id"]: row for row in read_jsonl(args.queries)}
    missing = [query_id for query_id in wanted if query_id not in by_id]
    if missing:
        raise SystemExit(f"unknown query ids: {missing}")
    rows = [by_id[query_id] for query_id in wanted]

    config_2k = load_system_config(args.config_2k)
    config_6k = load_system_config(args.config_6k)
    retriever = Retriever(config_2k.retrieval)
    generator = None if args.no_generate else AnswerGenerator(config_2k.model)
    verifier = None
    if config_2k.verification.enabled and generator is not None:
        from recipe_qa.verify.nli import NliVerifier

        verifier = NliVerifier(config_2k.verification.nli_model)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    short = _run_config(
        config_2k, rows, retriever, generator, verifier, args.out_dir / "ctx2k"
    )
    long = _run_config(
        config_6k, rows, retriever, generator, verifier, args.out_dir / "ctx6k"
    )

    metadata = {
        "commit": _git_head(),
        "queries": str(args.queries),
        "selected_query_ids": wanted,
        "n": len(rows),
        "sha256": {
            "config_2k": _sha256(args.config_2k),
            "config_6k": _sha256(args.config_6k),
            "query_ids": _sha256(args.query_ids_file),
        },
    }
    (args.out_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "# A7: agent context budget 2k vs 6k (dev)",
        "",
        "- Commit: `{}`".format(metadata["commit"]),
        "- Queries: 20 dev IDs fixed before the run (`redteam/a7_query_ids.txt`).",
        "- Config 2k: `{}` (`{}`)".format(
            args.config_2k, metadata["sha256"]["config_2k"]
        ),
        "- Config 6k: `{}` (`{}`)".format(
            args.config_6k, metadata["sha256"]["config_6k"]
        ),
        "- Effective knob: `agent.max_context_tokens`; `budget.context_tokens` stays",
        "  2.000 in both configs because the controller does not read it.",
        "",
        "## Hasil",
        "",
        "| Metrik | 2k | 6k |",
        "| --- | ---: | ---: |",
    ]
    for key in (
        "n",
        "schema_valid_rate",
        "end_task_success_rate",
        "abstain_rate",
        "mean_tool_calls",
        "mean_tokens",
        "p95_tokens",
        "budget_overruns",
        "mean_tool_correctness",
        "latency_p50_ms",
        "latency_p95_ms",
    ):
        lines.append(f"| {key} | {_fmt(short[key])} | {_fmt(long[key])} |")
    lines.extend(
        [
            "",
            "## Interpretasi",
            "",
            "- Konteks 6k memberi ruang observasi lebih banyak, tetapi biaya token",
            "  dan latency juga naik.",
            "- Kalau kualitas tidak naik, 2k lebih murah; kalau 6k menaikkan",
            "  success tanpa budget overrun, 6k lebih baik.",
            "- Ini dev-only; jangan memilih setting dari test-50.",
            "",
            "## Batasan",
            "",
            "- Model 0.5B dan 20 query dev; selisih kecil tidak stabil.",
            "- `agent.tokens` adalah estimasi 4 karakter/token, bukan tokenizer asli.",
            "- `budget.context_tokens` tidak terhubung ke controller; lihat catatan",
            "  deviasi di handoff.",
            "",
            "## Reproduksi",
            "",
            "```sh",
            "uv run python tools/eval_a7.py \\",
            "  --config-2k configs/a7_ctx2k.yaml \\",
            "  --config-6k configs/a7_ctx6k.yaml \\",
            "  --queries benchmark/queries_train.jsonl \\",
            "  --query-ids-file redteam/a7_query_ids.txt \\",
            "  --out-dir artifacts/runs/a7 \\",
            "  --report reports/a7_dev.md",
            "```",
            "",
        ]
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"ctx2k": short, "ctx6k": long}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
