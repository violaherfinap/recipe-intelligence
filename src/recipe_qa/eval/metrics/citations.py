"""Citation precision and recall from final answer payloads."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence

from .claims import citation_precision, citation_recall
from .stats import summarize


def retrieved_ids(row: Mapping[str, object]) -> set[str]:
    retrieved = row.get("retrieved") or []
    ids: set[str] = set()
    for item in retrieved:
        if isinstance(item, Mapping) and item.get("passage_id") is not None:
            ids.add(str(item["passage_id"]))
    return ids


def citation_counts(
    payload: Mapping[str, object] | None,
    known_passage_ids: Iterable[str],
) -> dict[str, int]:
    if not payload:
        return {
            "total_citations": 0,
            "valid_citations": 0,
            "supported_claims": 0,
            "supported_with_citation": 0,
        }
    known = set(known_passage_ids)
    claims = payload.get("claims") or []
    total = 0
    valid = 0
    supported = 0
    supported_with_citation = 0
    for claim in claims:
        if not isinstance(claim, Mapping):
            continue
        evidence = [
            *(claim.get("evidence_for") or []),
            *(claim.get("evidence_against") or []),
        ]
        claim_valid = False
        for item in evidence:
            if not isinstance(item, Mapping):
                continue
            total += 1
            if str(item.get("passage_id")) in known:
                valid += 1
                claim_valid = True
        if claim.get("verdict") == "SUPPORTED":
            supported += 1
            if claim_valid:
                supported_with_citation += 1
    return {
        "total_citations": total,
        "valid_citations": valid,
        "supported_claims": supported,
        "supported_with_citation": supported_with_citation,
    }


def evaluate_citations(
    rows: Sequence[Mapping[str, object]],
    *,
    resamples: int = 1000,
    seed: int = 0,
) -> dict[str, object]:
    precisions: list[float] = []
    recalls: list[float] = []
    total_citations = 0
    valid_citations = 0
    for row in rows:
        payload = row.get("answer")
        counts = citation_counts(
            payload if isinstance(payload, Mapping) else None,
            retrieved_ids(row),
        )
        total_citations += counts["total_citations"]
        valid_citations += counts["valid_citations"]
        if counts["total_citations"] > 0:
            precisions.append(
                citation_precision(counts["valid_citations"], counts["total_citations"])
            )
        if counts["supported_claims"] > 0:
            recalls.append(
                citation_recall(
                    counts["supported_with_citation"],
                    counts["supported_claims"],
                )
            )
    return {
        "n_queries": len(rows),
        "total_citations": total_citations,
        "valid_citations": valid_citations,
        "precision": summarize(precisions, resamples=resamples, seed=seed),
        "recall": summarize(recalls, resamples=resamples, seed=seed),
    }
