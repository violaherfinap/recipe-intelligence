"""Temporal accuracy and stale-evidence rate for temporal queries."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from recipe_qa.verify.temporal import claim_years

from .stats import summarize


def _hit_years(row: Mapping[str, object]) -> dict[str, int | None]:
    years: dict[str, int | None] = {}
    for item in row.get("retrieved") or []:
        if not isinstance(item, Mapping):
            continue
        passage_id = item.get("passage_id")
        if passage_id is None:
            continue
        year = item.get("source_year")
        years[str(passage_id)] = int(year) if year is not None else None
    return years


def _item_year(item: Mapping[str, object], hit_years: Mapping[str, int | None]) -> int | None:
    year = item.get("source_year")
    if year is not None:
        return int(year)
    return hit_years.get(str(item.get("passage_id")))


def claim_temporal_counts(
    payload: Mapping[str, object] | None,
    hit_years: Mapping[str, int | None],
    as_of: int | None,
) -> dict[str, int]:
    if not payload or payload.get("abstain"):
        return {
            "claims": 0,
            "after_as_of_claims": 0,
            "stale_evidence": 0,
            "evidence_checked": 0,
        }
    claims = payload.get("claims") or []
    after_as_of_claims = 0
    stale_evidence = 0
    evidence_checked = 0
    for claim in claims:
        if not isinstance(claim, Mapping):
            continue
        limit = claim.get("as_of")
        limit = int(limit) if limit is not None else as_of
        years = claim_years(str(claim.get("claim", "")))
        if limit is not None and any(year > limit for year in years):
            after_as_of_claims += 1
        evidence = [
            *(claim.get("evidence_for") or []),
            *(claim.get("evidence_against") or []),
        ]
        for item in evidence:
            if not isinstance(item, Mapping):
                continue
            year = _item_year(item, hit_years)
            if year is None:
                continue
            evidence_checked += 1
            out_of_range = limit is not None and year > limit
            mismatched = len(years) == 1 and year != years[0]
            if out_of_range or mismatched:
                stale_evidence += 1
    return {
        "claims": len(claims),
        "after_as_of_claims": after_as_of_claims,
        "stale_evidence": stale_evidence,
        "evidence_checked": evidence_checked,
    }


def evaluate_temporal(
    rows: Sequence[Mapping[str, object]],
    queries: Mapping[str, Mapping[str, object]],
    *,
    resamples: int = 1000,
    seed: int = 0,
) -> dict[str, object]:
    accuracy: list[float] = []
    stale_rates: list[float] = []
    total_stale = 0
    total_checked = 0
    abstained = 0
    temporal_queries = 0
    for row in rows:
        query_id = str(row.get("query_id"))
        query = queries.get(query_id, {})
        as_of = query.get("as_of")
        if as_of is None and query.get("slice") != "temporal":
            continue
        temporal_queries += 1
        payload = row.get("answer")
        if not isinstance(payload, Mapping) or payload.get("abstain"):
            abstained += 1
            continue
        counts = claim_temporal_counts(
            payload,
            _hit_years(row),
            int(as_of) if as_of is not None else None,
        )
        if counts["claims"] == 0:
            abstained += 1
            continue
        ok = counts["after_as_of_claims"] == 0 and counts["stale_evidence"] == 0
        accuracy.append(1.0 if ok else 0.0)
        total_stale += counts["stale_evidence"]
        total_checked += counts["evidence_checked"]
        if counts["evidence_checked"] > 0:
            stale_rates.append(counts["stale_evidence"] / counts["evidence_checked"])
    return {
        "n_temporal": temporal_queries,
        "n_scored": len(accuracy),
        "n_abstained": abstained,
        "accuracy": summarize(accuracy, resamples=resamples, seed=seed),
        "stale_evidence_rate": summarize(stale_rates, resamples=resamples, seed=seed),
        "stale_evidence": total_stale,
        "evidence_checked": total_checked,
    }
