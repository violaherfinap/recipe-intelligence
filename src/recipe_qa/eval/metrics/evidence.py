"""Evidence recall against frozen qrels, with n and confidence intervals."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from .retrieval import recall_at_k
from .stats import summarize


def evidence_recall_at_k(
    ranked_passage_ids: Sequence[str],
    relevance: Mapping[str, int],
    k: int,
    threshold: int = 1,
) -> float:
    return recall_at_k(ranked_passage_ids, relevance, k, threshold)


def evaluate_evidence(
    qrels: Mapping[str, Mapping[str, int]],
    rankings: Mapping[str, Sequence[str]],
    *,
    k: int = 10,
    threshold: int = 1,
    resamples: int = 1000,
    seed: int = 0,
) -> dict[str, object]:
    """Report recall@k over queries that have at least one relevant passage."""
    scores: list[float] = []
    for query_id, relevance in qrels.items():
        relevant = {
            passage_id for passage_id, grade in relevance.items() if grade >= threshold
        }
        if not relevant:
            continue
        scores.append(
            evidence_recall_at_k(rankings.get(query_id, ()), relevance, k, threshold)
        )
    summary = summarize(scores, resamples=resamples, seed=seed)
    return {
        "n": summary["n"],
        f"recall@{k}": summary,
        "threshold": threshold,
    }
