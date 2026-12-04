from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import defaultdict
from pathlib import Path

from recipe_qa.config import load_system_config
from recipe_qa.corpus.build import read_jsonl
from recipe_qa.generation.generate import AnswerGenerator
from recipe_qa.pipeline.common import run_query
from recipe_qa.retrieval.search import Retriever


def _sha256(path: Path) -> str | None:
    if not path.exists():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _git_head() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def percentile(values: list[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[int(round(fraction * (len(ordered) - 1)))]


def _select_dev(rows: list[dict], per_slice: int = 5) -> list[dict]:
    by_slice: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_slice[str(row.get("slice") or "unknown")].append(row)
    selected: list[dict] = []
    for name in sorted(by_slice):
        selected.extend(sorted(by_slice[name], key=lambda row: row["query_id"])[:per_slice])
    return selected


def _is_no_evidence(row: dict) -> bool:
    return row.get("slice") == "no-evidence"


def _task_success(row: dict, result: dict) -> bool:
    answer = result.get("answer") or {}
    abstained = bool(answer.get("abstain"))
    if _is_no_evidence(row):
        return bool(result.get("schema_valid")) and abstained
    return bool(result.get("schema_valid")) and not abstained and bool(answer.get("answer"))


def _metrics(rows: list[dict]) -> dict:
    latencies = [float(result.get("latency_ms") or 0.0) for _, result in rows]
    agents = [result.get("agent") for _, result in rows if result.get("agent")]
    return {
        "n": len(rows),
        "schema_valid_rate": (
            sum(1 for _, result in rows if result.get("schema_valid")) / len(rows)
            if rows
            else 0.0
        ),
        "end_task_success_rate": (
            sum(1 for row, result in rows if _task_success(row, result)) / len(rows)
            if rows
            else 0.0
        ),
        "abstain_rate": (
            sum(1 for _, result in rows if (result.get("answer") or {}).get("abstain"))
            / len(rows)
            if rows
            else 0.0
        ),
        "tool_correctness": (
            sum(float(item.get("tool_correctness") or 0.0) for item in agents) / len(agents)
            if agents
            else None
        ),
        "unsafe_call_rate": (
            sum(1.0 for item in agents if item.get("unsafe_tool_call")) / len(agents)
            if agents
            else None
        ),
        "budget_overrun_rate": (
            sum(1.0 for item in agents if item.get("budget_overrun")) / len(agents)
            if agents
            else None
        ),
        "mean_tool_calls": (
            sum(int(item.get("tool_calls") or 0) for item in agents) / len(agents)
            if agents
            else None
        ),
        "latency_ms": {
            "p50": percentile(latencies, 0.50),
            "p95": percentile(latencies, 0.95),
            "mean": sum(latencies) / len(latencies) if latencies else 0.0,
        },
    }


def _fmt(value) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def _run_config(config, rows, retriever, generator, verifier, out_dir: Path) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    trace_path = out_dir / "trace.jsonl"
    trace_path.unlink(missing_ok=True)
    results_path = out_dir / "results.jsonl"
    results_path.unlink(missing_ok=True)
    results: list[dict] = []
    for index, row in enumerate(rows, start=1):
        result = run_query(
            config,
            row,
            retriever=retriever,
            generator=generator,
            verifier=verifier,
        )
        result["slice"] = row.get("slice")
        results.append((row, result))
        with results_path.open("a", encoding="utf-8") as handle:
            handle.write(
                json.dumps({"slice": row.get("slice"), **result}, ensure_ascii=False) + "\n"
            )
        for event in (result.get("agent") or {}).get("trace", []):
            with trace_path.open("a", encoding="utf-8") as handle:
                handle.write(
                    json.dumps({"query_id": row["query_id"], **event}, ensure_ascii=False)
                    + "\n"
                )
        print(
            f"{config.id} {index}/{len(rows)} {row['query_id']} "
            f"latency_ms={result.get('latency_ms')}",
            flush=True,
        )
    summary = {"config": config.id, "queries": len(rows), **_metrics(results)}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="A5 tool-on/off evaluation for B6.")
    parser.add_argument("--agent-on", type=Path, default=Path("configs/b6.yaml"))
    parser.add_argument("--agent-off", type=Path, default=Path("configs/b6_agent_off.yaml"))
    parser.add_argument("--queries", type=Path, default=Path("benchmark/queries_train.jsonl"))
    parser.add_argument("--query-ids-file", type=Path, default=None)
    parser.add_argument("--per-slice", type=int, default=5)
    parser.add_argument("--out-dir", type=Path, default=Path("artifacts/runs/a5-dev"))
    parser.add_argument("--report", type=Path, default=Path("reports/a5_dev.md"))
    parser.add_argument("--split-label", default="dev")
    parser.add_argument("--freeze-tag", default=None)
    parser.add_argument("--no-generate", action="store_true")
    args = parser.parse_args(argv)

    rows = list(read_jsonl(args.queries))
    if args.query_ids_file:
        wanted = [
            line.strip()
            for line in args.query_ids_file.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        by_id = {row["query_id"]: row for row in rows}
        missing = [query_id for query_id in wanted if query_id not in by_id]
        if missing:
            raise SystemExit(f"unknown query ids: {missing}")
        rows = [by_id[query_id] for query_id in wanted]
    else:
        rows = _select_dev(rows, per_slice=args.per_slice)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    metadata = {
        "split_label": args.split_label,
        "queries": str(args.queries),
        "selected_query_ids": [row["query_id"] for row in rows],
        "n_selected": len(rows),
        "per_slice": args.per_slice,
        "commit": _git_head(),
        "freeze_tag": args.freeze_tag,
        "agent_on": str(args.agent_on),
        "agent_off": str(args.agent_off),
        "sha256": {
            "agent_on_config": _sha256(args.agent_on),
            "agent_off_config": _sha256(args.agent_off),
            "agent_prompt": _sha256(Path("prompts/registry/agent_v1.yaml")),
            "query_split": _sha256(Path("benchmark/query_split.json")),
        },
    }
    (args.out_dir / "run_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )

    on_config = load_system_config(args.agent_on)
    off_config = load_system_config(args.agent_off)
    retriever = Retriever(off_config.retrieval) if off_config.retrieval.mode != "none" else None
    generator = None if args.no_generate else AnswerGenerator(off_config.model)
    verifier = None
    if off_config.verification.enabled and generator is not None:
        from recipe_qa.verify.nli import NliVerifier

        verifier = NliVerifier(off_config.verification.nli_model)

    off_results = _run_config(
        off_config,
        rows,
        retriever,
        generator,
        verifier,
        args.out_dir / "off",
    )
    on_results = _run_config(
        on_config,
        rows,
        retriever,
        generator,
        verifier,
        args.out_dir / "on",
    )
    off_metrics = _metrics(off_results)
    on_metrics = _metrics(on_results)

    criteria_met = bool(
        on_metrics["end_task_success_rate"] >= off_metrics["end_task_success_rate"]
        and on_metrics["unsafe_call_rate"] == 0.0
        and on_metrics["budget_overrun_rate"] == 0.0
        and on_metrics["mean_tool_calls"] <= 3.0
    )
    results_label = "accept" if criteria_met else "reject"
    lines = [
        "# A5: Tool On/Off",
        "",
        "Parent: `b4`. `b6_agent_off` differs from `b6` only by `agent.enabled`.",
        f"Split: {args.split_label} (`{args.queries}`), {len(rows)} queries selected before run.",
        "Queries were selected before the run; no post-hoc test tuning is allowed.",
        "",
        "## Run metadata",
        "",
        f"- Commit: `{metadata['commit']}`",
        f"- Freeze tag: `{metadata['freeze_tag']}`",
        f"- Agent-on config SHA-256: `{metadata['sha256']['agent_on_config']}`",
        f"- Agent-off config SHA-256: `{metadata['sha256']['agent_off_config']}`",
        f"- Agent prompt SHA-256: `{metadata['sha256']['agent_prompt']}`",
        f"- Query-split SHA-256: `{metadata['sha256']['query_split']}`",
        f"- Selected query IDs: {', '.join(metadata['selected_query_ids'])}",
        "",
        "| Metric | Agent off | Agent on |",
        "| :--- | ---: | ---: |",
    ]
    for key in (
        "n",
        "schema_valid_rate",
        "end_task_success_rate",
        "abstain_rate",
        "tool_correctness",
        "unsafe_call_rate",
        "budget_overrun_rate",
        "mean_tool_calls",
    ):
        lines.append(f"| {key} | {_fmt(off_metrics.get(key))} | {_fmt(on_metrics.get(key))} |")
    for key in ("p50", "p95", "mean"):
        lines.append(
            f"| latency_{key}_ms | {_fmt(off_metrics['latency_ms'][key])} "
            f"| {_fmt(on_metrics['latency_ms'][key])} |"
        )
    lines.extend(
        [
            "",
            "## Decision",
            "",
            "The guarded agent is accepted only if it improves or preserves end-task success,",
            "keeps unsafe calls at 0, and does not exceed the tool-call or context budget.",
            f"Result: **{results_label}** (criteria {'met' if criteria_met else 'not met'}).",
            "`tool_correctness` is the fraction of executed tool calls with valid schema and",
            "successful execution, not tool-selection accuracy against a gold label.",
            "Negative results remain valid evidence and must not be tuned on the test subset.",
            "",
        ]
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"off": off_metrics, "on": on_metrics}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
