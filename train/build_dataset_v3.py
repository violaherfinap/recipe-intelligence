from __future__ import annotations

import argparse
import json
from pathlib import Path

from recipe_qa.corpus.build import read_jsonl
from recipe_qa.training.dataset import DEFAULT_REGISTRY
from recipe_qa.training.dataset_v3 import DEFAULT_QUOTAS, build_result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the LoRA dataset v3.")
    parser.add_argument("--docs", type=Path, default=Path("data/processed/docs.jsonl"))
    parser.add_argument(
        "--passages",
        type=Path,
        default=Path("data/processed/passages.jsonl"),
    )
    parser.add_argument("--out", type=Path, default=Path("train/dataset_v3.jsonl"))
    parser.add_argument(
        "--audit-out",
        type=Path,
        default=Path("train/dataset_v3_audit.json"),
    )
    parser.add_argument(
        "--hash-out",
        type=Path,
        default=Path("train/dataset_v3.sha256"),
    )
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--exclude-year", type=int, default=1824)
    parser.add_argument("--split", default="train")
    args = parser.parse_args(argv)

    docs = {str(row["doc_id"]): row for row in read_jsonl(args.docs)}
    passages = list(read_jsonl(args.passages))
    result = build_result(
        docs,
        passages,
        out_path=args.out,
        audit_path=args.audit_out,
        sha256_path=args.hash_out,
        seed=args.seed,
        quotas=DEFAULT_QUOTAS,
        exclude_year=args.exclude_year,
        split=args.split,
        registry=args.registry,
    )
    print(json.dumps(result.audit, indent=2, ensure_ascii=False))
    print(f"written: {result.path} ({result.total} examples)")
    print(f"sha256: {result.sha256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
