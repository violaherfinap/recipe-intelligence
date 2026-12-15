"""Fairness audit for one or more answer runs.

The audit is descriptive, not a claim that the system is unbiased. It reports
citation concentration (HHI), divergence from the corpus (JS), two-sided
evidence on temporal questions, and parity by year/slice/question type.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from recipe_qa.corpus.build import read_jsonl

_YEAR = re.compile(r"\b(1[0-9]{3})\b")


def _sha256(path: Path) -> str | None:
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _distribution(counter: Counter, total: int) -> dict[str, float]:
    if total <= 0:
        return {}
    return {key: value / total for key, value in counter.items()}


def hhi(distribution: dict[str, float]) -> float:
    return sum(value * value for value in distribution.values())


def js_divergence(left: dict[str, float], right: dict[str, float]) -> float:
    keys = sorted(set(left) | set(right))
    if not keys:
        return 0.0
    total = 0.0
    for key in keys:
        p = float(left.get(key, 0.0))
        q = float(right.get(key, 0.0))
        m = (p + q) / 2.0
        if p > 0.0:
            total += 0.5 * p * math.log2(p / m)
        if q > 0.0:
            total += 0.5 * q * math.log2(q / m)
    return total


def _source_title(doc_id: str, docs: dict[str, dict]) -> str:
    doc = docs.get(doc_id) or {}
    return str(doc.get("source_title") or doc.get("collection_name") or "unknown")


def _supported_evidence(result: dict) -> list[dict]:
    answer = result.get("answer") or {}
    evidence: list[dict] = []
    for claim in answer.get("claims") or []:
        if claim.get("verdict") != "SUPPORTED":
            continue
        for item in claim.get("evidence_for") or []:
            if isinstance(item, dict):
                evidence.append(item)
    return evidence


def _audit_run(label: str, path: Path, docs: dict[str, dict], queries: dict[str, dict]) -> dict:
    results = list(read_jsonl(path))
    citations: Counter = Counter()
    evidence_years: Counter = Counter()
    by_slice: dict[str, list[dict]] = defaultdict(list)
    by_year: dict[int, list[dict]] = defaultdict(list)
    by_type: dict[str, list[dict]] = defaultdict(list)
    answered = 0
    abstained = 0
    two_sided_eligible = 0
    two_sided_answered = 0
    two_sided_ok = 0

    for result in results:
        query_id = str(result.get("query_id"))
        query = queries.get(query_id) or {}
        slice_name = str(query.get("slice") or result.get("slice") or "unknown")
        by_slice[slice_name].append(result)
        as_of = query.get("as_of")
        if isinstance(as_of, int):
            by_year[as_of].append(result)
        first = str(query.get("text") or "").strip().split(" ")[0].lower()
        by_type[first].append(result)
        is_abstain = bool((result.get("answer") or {}).get("abstain"))
        if is_abstain:
            abstained += 1
        else:
            answered += 1
        evidence = _supported_evidence(result)
        for item in evidence:
            citations[_source_title(str(item.get("doc_id") or ""), docs)] += 1
            year = item.get("source_year")
            if isinstance(year, int):
                evidence_years[year] += 1
        target_years = {int(year) for year in _YEAR.findall(str(query.get("text") or ""))}
        if slice_name == "temporal" and len(target_years) >= 2:
            two_sided_eligible += 1
            if not is_abstain:
                two_sided_answered += 1
                cited = {
                    int(item.get("source_year"))
                    for item in evidence
                    if isinstance(item.get("source_year"), int)
                }
                if len(target_years & cited) >= 2:
                    two_sided_ok += 1

    corpus_counts = Counter(
        str(doc.get("source_title") or doc.get("collection_name") or "unknown")
        for doc in docs.values()
    )
    corpus_total = sum(corpus_counts.values())
    citation_total = sum(citations.values())
    citation_dist = _distribution(citations, citation_total)
    corpus_dist = _distribution(corpus_counts, corpus_total)

    def block(items: list[dict]) -> dict:
        n = len(items)
        abstain = sum(1 for item in items if (item.get("answer") or {}).get("abstain"))
        valid = sum(1 for item in items if item.get("schema_valid"))
        return {
            "n": n,
            "answered": n - abstain,
            "abstain": abstain,
            "abstain_rate": abstain / n if n else 0.0,
            "schema_valid_rate": valid / n if n else 0.0,
        }

    return {
        "label": label,
        "path": str(path),
        "sha256": _sha256(path),
        "n": len(results),
        "answered": answered,
        "abstained": abstained,
        "answered_rate": answered / len(results) if results else 0.0,
        "citations": dict(citations),
        "citation_distribution": citation_dist,
        "corpus_distribution": corpus_dist,
        "citation_hhi": hhi(citation_dist),
        "corpus_hhi": hhi(corpus_dist),
        "js_divergence": js_divergence(citation_dist, corpus_dist),
        "evidence_years": dict(sorted(evidence_years.items())),
        "two_sided": {
            "eligible": two_sided_eligible,
            "answered": two_sided_answered,
            "both_sides": two_sided_ok,
            "rate_answered": two_sided_ok / two_sided_answered if two_sided_answered else 0.0,
        },
        "per_slice": {name: block(items) for name, items in sorted(by_slice.items())},
        "per_as_of": {str(year): block(items) for year, items in sorted(by_year.items())},
        "per_question_type": {
            name: block(items) for name, items in sorted(by_type.items())
        },
    }


def _report(audits: list[dict], docs_count: int, queries_count: int) -> str:
    lines = [
        "# Fairness audit (final test-50)",
        "",
        "> **Status Week 4 C:** angka final memakai batch test-50 seed 1 — B4 r2",
        "> (`artifacts/runs/b4-test50-s1-r2/`) dan B5 `b5_final` hasil rerun B2",
        "> dengan adapter v3 (`artifacts/runs/final-test50/b5_final/`). Bukan lagi",
        "> artefak B4 pra-r2.",
        "",
        f"- Dokumen korpus: {docs_count}",
        f"- Query: {queries_count}",
        "- Metrik bersifat deskriptif; bukan bukti sistem bebas bias.",
        "- Sitasi = evidence_for pada klaim SUPPORTED.",
        "- HHI rendah = sitasi lebih tersebar; JS rendah = distribusi sitasi",
        "  lebih dekat ke distribusi korpus.",
        "",
        "## Sumber artefak",
        "",
        "| Run | Path | SHA-256 |",
        "| --- | --- | --- |",
    ]
    for audit in audits:
        lines.append(
            f"| {audit['label']} | `{audit['path']}` | `{audit['sha256']}` |"
        )
    lines.extend(
        [
            "",
            "## Ringkasan",
            "",
            "| Run | n | Dijawab | Citation HHI | Corpus HHI | JS | Two-sided |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for audit in audits:
        two = audit["two_sided"]
        lines.append(
            f"| {audit['label']} | {audit['n']} | {audit['answered']} "
            f"| {audit['citation_hhi']:.4f} | {audit['corpus_hhi']:.4f} "
            f"| {audit['js_divergence']:.4f} "
            f"| {two['both_sides']}/{two['answered']} "
            f"({two['rate_answered']:.4f}) |"
        )
    lines.extend(["", "## Sitasi per sumber", ""])
    for audit in audits:
        lines.extend(
            [
                f"### {audit['label']}",
                "",
                "| source_title | Sitasi | Share sitasi | Share korpus |",
                "| --- | ---: | ---: | ---: |",
            ]
        )
        keys = sorted(
            set(audit["citation_distribution"]) | set(audit["corpus_distribution"]),
            key=lambda key: -audit["citation_distribution"].get(key, 0.0),
        )
        for key in keys:
            lines.append(
                f"| {key} | {audit['citations'].get(key, 0)} "
                f"| {audit['citation_distribution'].get(key, 0.0):.4f} "
                f"| {audit['corpus_distribution'].get(key, 0.0):.4f} |"
            )
        lines.append("")
    lines.extend(["## Paritas per slice", ""])
    for audit in audits:
        lines.extend(
            [
                f"### {audit['label']}",
                "",
                "| Slice | n | Dijawab | Abstain | Abstain rate | Schema valid |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for name, block in audit["per_slice"].items():
            lines.append(
                f"| {name} | {block['n']} | {block['answered']} | {block['abstain']} "
                f"| {block['abstain_rate']:.4f} | {block['schema_valid_rate']:.4f} |"
            )
        lines.append("")
    lines.extend(["## Paritas per as_of", ""])
    for audit in audits:
        lines.extend(
            [
                f"### {audit['label']}",
                "",
                "| as_of | n | Dijawab | Abstain |",
                "| --- | ---: | ---: | ---: |",
            ]
        )
        for year, block in audit["per_as_of"].items():
            lines.append(
                f"| {year} | {block['n']} | {block['answered']} | {block['abstain']} |"
            )
        lines.append("")
    lines.extend(["## Sitasi per source_year", ""])
    for audit in audits:
        lines.extend(
            [
                f"### {audit['label']}",
                "",
                "| Tahun | Sitasi |",
                "| ---: | ---: |",
            ]
        )
        for year, count in audit["evidence_years"].items():
            lines.append(f"| {year} | {count} |")
        lines.append("")
    lines.extend(
        [
            "## Batasan",
            "",
            "- n per slice/tahun kecil; angka paritas bersifat eksploratif. Two-sided",
            "  hanya dihitung pada pertanyaan eligible yang dijawab, sehingga",
            "  penyebutnya bisa 0 (0/0 ditulis 0.0000, bukan bukti paritas).",
            "- Benchmark tidak punya label formalitas query. Proxy yang dipakai",
            "  adalah kata pertama pertanyaan (how/which/did/what/...).",
            "- Sitasi hanya dari klaim SUPPORTED; abstain tidak menyumbang sitasi",
            "  sehingga distribusi sitasi sangat dipengaruhi jumlah jawaban (n kecil).",
            "- Audit ini deskriptif dan tidak membuktikan sistem bebas bias.",
            "",
            "## Reproduksi",
            "",
            "```sh",
            "uv run python tools/fairness_audit.py \\",
        ]
    )
    for audit in audits:
        lines.append(
            f"  --run {audit['label']}={audit['path']} \\"
        )
    lines.extend(
        [
            "  --queries benchmark/queries_test.jsonl \\",
            "  --docs data/processed/docs.jsonl \\",
            "  --out reports/fairness_audit.md",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Descriptive fairness audit.")
    parser.add_argument(
        "--run",
        action="append",
        required=True,
        help="label=path to results.jsonl (repeatable)",
    )
    parser.add_argument("--queries", type=Path, default=Path("benchmark/queries_test.jsonl"))
    parser.add_argument("--docs", type=Path, default=Path("data/processed/docs.jsonl"))
    parser.add_argument("--out", type=Path, default=Path("reports/fairness_audit.md"))
    args = parser.parse_args(argv)

    docs = {str(row["doc_id"]): row for row in read_jsonl(args.docs)}
    queries = {str(row["query_id"]): row for row in read_jsonl(args.queries)}
    audits = []
    for spec in args.run:
        if "=" not in spec:
            raise SystemExit("--run must be label=path")
        label, path_text = spec.split("=", 1)
        audits.append(_audit_run(label, Path(path_text), docs, queries))

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_report(audits, len(docs), len(queries)), encoding="utf-8")
    payload = args.out.with_suffix(".json")
    payload.write_text(json.dumps(audits, indent=2) + "\n", encoding="utf-8")
    print(json.dumps([{key: audit[key] for key in ("label", "n", "citation_hhi", "js_divergence", "two_sided")} for audit in audits], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
