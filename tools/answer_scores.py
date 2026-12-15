"""Build blind correctness sheets and score them per config."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from recipe_qa.eval.metrics.answer import (
    aggregate_correctness,
    apply_scores,
    build_score_template,
    support_summary,
)

EVIDENCE_LIMIT = 3


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def _evidence(row: dict) -> list[dict]:
    payload = row.get("answer") or {}
    evidence: list[dict] = []
    seen: set[str] = set()
    for claim in payload.get("claims") or []:
        for item in claim.get("evidence_for") or []:
            passage_id = str(item.get("passage_id"))
            if passage_id in seen:
                continue
            seen.add(passage_id)
            evidence.append(
                {
                    "passage_id": passage_id,
                    "span": item.get("span", ""),
                }
            )
            if len(evidence) >= EVIDENCE_LIMIT:
                return evidence
    for hit in row.get("retrieved") or []:
        passage_id = str(hit.get("passage_id"))
        if passage_id in seen:
            continue
        seen.add(passage_id)
        evidence.append({"passage_id": passage_id, "span": str(hit.get("text", ""))[:500]})
        if len(evidence) >= EVIDENCE_LIMIT:
            break
    return evidence


def blind_items(
    manifest_path: Path,
    *,
    per_config: int,
    seed: int,
) -> tuple[list[dict], list[dict]]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rng = random.Random(seed)
    items: list[dict] = []
    key: list[dict] = []
    for config_id, record in sorted(manifest["configs"].items()):
        results_path = Path(record["out_dir"]) / "results.jsonl"
        rows = read_jsonl(results_path)
        if per_config > 0 and len(rows) > per_config:
            rows = rng.sample(rows, per_config)
        rows.sort(key=lambda row: str(row.get("query_id")))
        for row in rows:
            sample_id = f"s{len(items) + 1:04d}"
            payload = row.get("answer") or {}
            items.append(
                {
                    "sample_id": sample_id,
                    "query_id": row.get("query_id"),
                    "question": row.get("question", ""),
                    "answer": payload.get("answer", ""),
                    "evidence": _evidence(row),
                }
            )
            key.append(
                {
                    "sample_id": sample_id,
                    "config_id": config_id,
                    "query_id": row.get("query_id"),
                }
            )
    rng.shuffle(items)
    rng.shuffle(key)
    return items, key


def write_template(items: list[dict], path: Path) -> None:
    template = build_score_template(items)
    write_jsonl(path, template)


def score_sheet(
    template_path: Path,
    scores_path: Path,
    key_path: Path,
) -> dict[str, object]:
    template = read_jsonl(template_path)
    scores = read_jsonl(scores_path)
    key = {row["sample_id"]: row for row in read_jsonl(key_path)}
    filled = apply_scores(template, scores)
    for row in filled:
        config = key.get(str(row["sample_id"]), {}).get("config_id")
        row["config_id"] = config
    correctness = aggregate_correctness(filled)
    support: dict[str, dict[str, object]] = {}
    by_config: dict[str, list[int]] = {}
    for row in filled:
        score = row.get("evidence_support")
        if score is None:
            continue
        by_config.setdefault(str(row.get("config_id")), []).append(int(score))
    for config, values in sorted(by_config.items()):
        support[config] = dict(support_summary(values))
    return {
        "n_scored": sum(1 for row in filled if row.get("correctness") is not None),
        "n_expected": len(filled),
        "correctness": correctness,
        "evidence_support": support,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Blind answer correctness sheets.")
    sub = parser.add_subparsers(dest="command", required=True)

    template_cmd = sub.add_parser("template", help="sample blind items from a manifest")
    template_cmd.add_argument("--manifest", type=Path, required=True)
    template_cmd.add_argument("--per-config", type=int, default=30)
    template_cmd.add_argument("--seed", type=int, default=1)
    template_cmd.add_argument(
        "--out-template", type=Path, default=Path("artifacts/audit/answer_scores_template.jsonl")
    )
    template_cmd.add_argument(
        "--out-key", type=Path, default=Path("artifacts/audit/answer_scores_key.jsonl")
    )

    score_cmd = sub.add_parser("score", help="merge scores and aggregate per config")
    score_cmd.add_argument(
        "--template", type=Path, default=Path("artifacts/audit/answer_scores_template.jsonl")
    )
    score_cmd.add_argument(
        "--scores", type=Path, default=Path("artifacts/audit/answer_scores_filled.jsonl")
    )
    score_cmd.add_argument(
        "--key", type=Path, default=Path("artifacts/audit/answer_scores_key.jsonl")
    )
    score_cmd.add_argument(
        "--out", type=Path, default=Path("artifacts/audit/answer_scores.json")
    )

    args = parser.parse_args(argv)
    if args.command == "template":
        items, key = blind_items(
            args.manifest,
            per_config=args.per_config,
            seed=args.seed,
        )
        write_template(items, args.out_template)
        write_jsonl(args.out_key, key)
        print(json.dumps({"items": len(items), "template": str(args.out_template)}, indent=2))
        return 0

    report = score_sheet(args.template, args.scores, args.key)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
