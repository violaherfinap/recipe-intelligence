"""Slice an OOD 1824 evaluation from existing B5 result files.

The OOD set is every benchmark query that targets the held-out year 1824:
12 queries from train-65 and 10 from test-50. The tool only reads existing
result files; it never selects parameters or changes a config.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from recipe_qa.corpus.build import read_jsonl


def is_1824(row: dict[str, Any]) -> bool:
    """True when the query targets the held-out 1824 edition."""

    text = str(row.get("text") or row.get("question") or "")
    if "1824" in text:
        return True
    if row.get("as_of") == 1824:
        return True
    filters = row.get("filter") or {}
    return filters.get("year_min") == 1824 and filters.get("year_max") == 1824


def load_queries(paths: list[Path]) -> dict[str, dict[str, Any]]:
    queries: dict[str, dict[str, Any]] = {}
    for path in paths:
        split = "test" if "test" in path.stem else "train"
        for row in read_jsonl(path):
            if is_1824(row):
                queries[row["query_id"]] = {**row, "split": split}
    return queries


def load_results(path: Path) -> dict[str, dict[str, Any]]:
    return {row["query_id"]: row for row in read_jsonl(path)}


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    answered = [
        row["query_id"]
        for row in rows
        if not (row.get("answer") or {}).get("abstain", True)
    ]
    reasons = Counter(
        str((row.get("answer") or {}).get("abstain_reason") or "answered")
        for row in rows
    )
    slices: dict[str, dict[str, int]] = {}
    for row in rows:
        name = str(row.get("slice") or "unknown")
        bucket = slices.setdefault(name, {"n": 0, "abstain": 0, "answered": 0})
        bucket["n"] += 1
        if row["query_id"] in answered:
            bucket["answered"] += 1
        else:
            bucket["abstain"] += 1
    return {
        "n": len(rows),
        "schema_valid": sum(1 for row in rows if row.get("schema_valid")),
        "abstain": len(rows) - len(answered),
        "answered": len(answered),
        "answered_query_ids": answered,
        "abstain_reasons": dict(sorted(reasons.items())),
        "per_slice": dict(sorted(slices.items())),
    }


def run_summary(
    results: dict[str, dict[str, Any]],
    queries: dict[str, dict[str, Any]],
    *,
    allow_partial: bool = False,
) -> dict[str, Any]:
    rows = []
    missing = []
    for query_id, query in queries.items():
        result = results.get(query_id)
        if result is None:
            if allow_partial:
                missing.append(query_id)
                continue
            raise SystemExit(f"missing result for {query_id}")
        rows.append(
            {
                **result,
                "slice": query.get("slice"),
                "split": query["split"],
                "text": query.get("text"),
                "gold_claims": query.get("gold_claims") or [],
            }
        )
    overall = summarize(rows)
    by_split = {
        split: summarize([row for row in rows if row["split"] == split])
        for split in ("train", "test")
        if any(row["split"] == split for row in rows)
    }
    return {
        **overall,
        "by_split": by_split,
        "missing_query_ids": missing,
        "queries": rows,
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# B5 OOD 1824 - Held-out Year Evaluation",
        "",
        "- **Definition:** every benchmark query that targets 1824",
        f"- **Queries:** {payload['queries']['train']} train-65 + "
        f"{payload['queries']['test']} test-50 = {payload['queries']['total']}",
        "- **K10 source:** B5 train-65 r2 + B5 test-50 OOD subset",
        "- **K3 source:** B5 train-65 r2 only (no test-50 run)",
        "- **Files:** "
        + ", ".join(
            path
            for paths in payload.get("source_files", {}).values()
            for path in paths
        ),
        "",
        "## Summary",
        "",
        "| Run | n | Schema valid | Abstain | Answered |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for name, run in payload["runs"].items():
        lines.append(
            f"| {name} | {run['n']} | {run['schema_valid']} | "
            f"{run['abstain']} | {run['answered']} |"
        )
    lines += ["", "## Per split", ""]
    lines += [
        "| Run | Split | n | Schema valid | Abstain | Answered |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for name, run in payload["runs"].items():
        for split, block in run["by_split"].items():
            lines.append(
                f"| {name} | {split} | {block['n']} | {block['schema_valid']} | "
                f"{block['abstain']} | {block['answered']} |"
            )
    lines += [
        "",
        "## Catatan",
        "",
        "- B5 k3 hanya punya 12 query OOD di train-65; k3 tidak dijalankan di test-50.",
        "- Bagian test k10 adalah subset OOD 10 query dengan config beku, bukan run test-50 baru.",
        "- `answered` berarti tidak abstain, bukan berarti jawaban benar; tidak ada label manusia baru.",
        "- Query no-evidence yang abstain tetap dihitung abstain, bukan otomatis dinilai benar.",
        "",
        "## Per query",
        "",
    ]
    for name, run in payload["runs"].items():
        lines += [
            f"### {name}",
            "",
            "| Query | Split | Slice | Status | Reason | Answer | Gold |",
            "| --- | --- | --- | --- | --- | --- | --- |",
        ]
        for row in run["queries"]:
            answer = row.get("answer") or {}
            status = "abstain" if answer.get("abstain") else "answered"
            reason = str(answer.get("abstain_reason") or "—")
            text = str(answer.get("answer") or "—").replace("|", "\\|")
            gold = " / ".join(str(item) for item in row["gold_claims"]) or "—"
            gold = gold.replace("|", "\\|")
            lines.append(
                f"| {row['query_id']} | {row['split']} | {row.get('slice')} | "
                f"{status} | {reason} | {text} | {gold} |"
            )
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def parse_run(value: str) -> tuple[str, Path]:
    label, _, path = value.partition("=")
    if not label or not path:
        raise argparse.ArgumentTypeError("run must be LABEL=PATH")
    return label, Path(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queries", nargs="+", type=Path, required=True)
    parser.add_argument("--run", action="append", type=parse_run, required=True)
    parser.add_argument("--allow-partial", action="store_true")
    parser.add_argument("--out-json", type=Path, required=True)
    parser.add_argument("--out-md", type=Path, default=None)
    args = parser.parse_args(argv)

    queries = load_queries(args.queries)
    grouped: dict[str, dict[str, dict[str, Any]]] = {}
    sources: dict[str, list[str]] = {}
    for label, path in args.run:
        grouped.setdefault(label, {}).update(load_results(path))
        sources.setdefault(label, []).append(str(path))
    runs = {
        label: run_summary(results, queries, allow_partial=args.allow_partial)
        for label, results in grouped.items()
    }
    payload = {
        "generated_at": datetime.now(UTC).isoformat(),
        "definition": "benchmark queries targeting held-out year 1824",
        "queries": {
            "train": sum(1 for q in queries.values() if q["split"] == "train"),
            "test": sum(1 for q in queries.values() if q["split"] == "test"),
            "total": len(queries),
        },
        "source_files": sources,
        "runs": runs,
    }
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        write_markdown(payload, args.out_md)
    print(json.dumps({name: {k: v for k, v in run.items() if k != "queries"} for name, run in runs.items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
