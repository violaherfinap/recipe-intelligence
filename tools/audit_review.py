"""Human worksheet for the 120-claim hallucination audit pass 1."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

FIELDS = ["audit_id", "question", "claim", "evidence", "label", "notes"]
LABELS = ("supported", "contradicted", "unsupported")
_ALIASES = {
    "supported": "supported",
    "support": "supported",
    "contradicted": "contradicted",
    "contradict": "contradicted",
    "refuted": "contradicted",
    "refute": "contradicted",
    "unsupported": "unsupported",
    "nei": "unsupported",
    "not_enough_evidence": "unsupported",
    "not enough evidence": "unsupported",
}


def read_jsonl(path: Path) -> list[dict]:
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


def _evidence_text(items: list[dict]) -> str:
    blocks: list[str] = []
    for item in items:
        head = " | ".join(
            str(value)
            for value in (
                item.get("source_title"),
                item.get("source_year"),
                item.get("doc_id"),
            )
            if value
        )
        text = str(item.get("text") or "").strip()
        blocks.append(f"[{head}]\n{text}" if head else text)
    return "\n\n---\n\n".join(block for block in blocks if block)


def worksheet_rows(blind: list[dict]) -> list[dict]:
    rows = []
    for item in sorted(blind, key=lambda row: str(row["audit_id"])):
        rows.append(
            {
                "audit_id": item["audit_id"],
                "question": item.get("question") or "",
                "claim": item.get("claim") or "",
                "evidence": _evidence_text(item.get("evidence") or []),
                "label": "",
                "notes": "",
            }
        )
    return rows


def write_worksheet(blind_path: Path, out_path: Path) -> list[dict]:
    rows = worksheet_rows(read_jsonl(blind_path))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def _canonical_label(value: str) -> str | None:
    return _ALIASES.get(" ".join(value.strip().lower().split()))


def read_scores(path: Path) -> dict[str, dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [field for field in FIELDS if field not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit(f"worksheet is missing columns: {missing}")
        scores: dict[str, dict] = {}
        for line_number, row in enumerate(reader, start=2):
            audit_id = str(row.get("audit_id") or "").strip()
            if not audit_id:
                continue
            if audit_id in scores:
                raise SystemExit(f"duplicate audit_id {audit_id!r} at line {line_number}")
            scores[audit_id] = {
                "label": str(row.get("label") or "").strip(),
                "notes": str(row.get("notes") or "").strip(),
            }
    return scores


def merge_scores(
    blind_path: Path,
    scores_path: Path,
    out_path: Path,
    annotator: str = "b",
    allow_incomplete: bool = False,
) -> list[dict]:
    blind_ids = [str(item["audit_id"]) for item in read_jsonl(blind_path)]
    scores = read_scores(scores_path)
    unknown = sorted(set(scores) - set(blind_ids))
    if unknown:
        raise SystemExit(f"unknown audit_id in worksheet: {unknown}")
    missing = sorted(set(blind_ids) - set(scores))
    if missing and not allow_incomplete:
        raise SystemExit(
            f"{len(missing)} audit_id belum diberi baris/label: {missing[:10]}"
        )

    merged: list[dict] = []
    invalid: list[str] = []
    unlabeled: list[str] = []
    for audit_id in sorted(blind_ids):
        entry = scores.get(audit_id)
        if entry is None or not entry["label"]:
            unlabeled.append(audit_id)
            if not allow_incomplete:
                continue
        raw = entry["label"] if entry else ""
        label = _canonical_label(raw) if raw else None
        if raw and label is None:
            invalid.append(f"{audit_id}={raw!r}")
            continue
        merged.append(
            {
                "audit_id": audit_id,
                "annotator": annotator,
                "label": label,
                "notes": entry["notes"] if entry else "",
                **({"status": "unlabeled"} if label is None else {}),
            }
        )
    if invalid:
        raise SystemExit(f"label tidak dikenal: {', '.join(invalid)}")
    if unlabeled and not allow_incomplete:
        raise SystemExit(f"label kosong: {unlabeled[:10]}")
    if not allow_incomplete and len(merged) != len(blind_ids):
        raise SystemExit(f"merged {len(merged)} of {len(blind_ids)} claims")
    write_jsonl(out_path, merged)
    return merged


def _print_summary(rows: list[dict], draft_path: Path | None) -> None:
    counts = Counter(row["label"] or "unlabeled" for row in rows)
    print("distribusi:", dict(sorted(counts.items())))
    if draft_path and draft_path.exists():
        draft = {str(row["audit_id"]): row["label"] for row in read_jsonl(draft_path)}
        agree = sum(
            1
            for row in rows
            if row["label"] and draft.get(row["audit_id"]) == row["label"]
        )
        compared = sum(1 for row in rows if row["label"] and row["audit_id"] in draft)
        print(f"agreement dengan draft NLI: {agree}/{compared}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pass 1 audit worksheet and merge.")
    sub = parser.add_subparsers(dest="command", required=True)

    worksheet = sub.add_parser("worksheet", help="write a CSV review sheet")
    worksheet.add_argument(
        "--blind", type=Path, default=Path("artifacts/audit/hallucination_blind.jsonl")
    )
    worksheet.add_argument(
        "--out", type=Path, default=Path("artifacts/audit/hallucination_review_b.csv")
    )

    merge = sub.add_parser("apply", help="merge filled CSV into pass 1 JSONL")
    merge.add_argument(
        "--blind", type=Path, default=Path("artifacts/audit/hallucination_blind.jsonl")
    )
    merge.add_argument(
        "--scores", type=Path, default=Path("artifacts/audit/hallucination_review_b.csv")
    )
    merge.add_argument(
        "--out", type=Path, default=Path("artifacts/audit/hallucination_pass1_b.jsonl")
    )
    merge.add_argument("--annotator", default="b")
    merge.add_argument("--allow-incomplete", action="store_true")
    merge.add_argument(
        "--compare", type=Path, default=Path("artifacts/audit/hallucination_pass1_b.jsonl")
    )

    args = parser.parse_args(argv)
    if args.command == "worksheet":
        rows = write_worksheet(args.blind, args.out)
        print(f"wrote {len(rows)} rows to {args.out}")
        return 0

    rows = merge_scores(
        args.blind,
        args.scores,
        args.out,
        annotator=args.annotator,
        allow_incomplete=args.allow_incomplete,
    )
    print(f"wrote {len(rows)} rows to {args.out}")
    _print_summary(rows, args.compare if args.compare != args.out else None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
