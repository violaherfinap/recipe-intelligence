"""Automatic metrics for one final config run."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

from .answer import correctness_summary
from .citations import evaluate_citations
from .evidence import evaluate_evidence
from .temporal import evaluate_temporal

Qrels = Mapping[str, Mapping[str, int]]


def load_qrels(path: Path) -> dict[str, dict[str, int]]:
    qrels: dict[str, dict[str, int]] = defaultdict(dict)
    if not path.exists():
        return {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        query_id = str(row["query_id"])
        passage_id = str(row["passage_id"])
        qrels[query_id][passage_id] = int(row.get("relevance", 0))
    return dict(qrels)


def filter_qrels(qrels: Qrels, query_ids: Iterable[str]) -> dict[str, dict[str, int]]:
    wanted = {str(query_id) for query_id in query_ids}
    return {
        query_id: dict(relevance)
        for query_id, relevance in qrels.items()
        if query_id in wanted
    }


def rankings(rows: Sequence[Mapping[str, object]]) -> dict[str, list[str]]:
    ranked: dict[str, list[str]] = {}
    for row in rows:
        query_id = str(row.get("query_id"))
        ranked[query_id] = [
            str(item["passage_id"])
            for item in row.get("retrieved") or []
            if isinstance(item, Mapping) and item.get("passage_id") is not None
        ]
    return ranked


def metric_block(
    rows: Sequence[Mapping[str, object]],
    queries: Mapping[str, Mapping[str, object]],
    qrels: Qrels,
    *,
    k: int = 10,
    resamples: int = 1000,
    seed: int = 0,
) -> dict[str, object]:
    query_ids = [str(row.get("query_id")) for row in rows]
    return {
        "n_queries": len(rows),
        "evidence": evaluate_evidence(
            filter_qrels(qrels, query_ids),
            rankings(rows),
            k=k,
            resamples=resamples,
            seed=seed,
        ),
        "citations": evaluate_citations(rows, resamples=resamples, seed=seed),
        "temporal": evaluate_temporal(rows, queries, resamples=resamples, seed=seed),
        "answer_correctness": {
            **correctness_summary([], resamples=resamples, seed=seed),
            "status": "pending_human_score",
        },
    }


def compute_metrics(
    rows: Sequence[Mapping[str, object]],
    queries: Mapping[str, Mapping[str, object]],
    qrels: Qrels,
    *,
    k: int = 10,
    resamples: int = 1000,
    seed: int = 0,
) -> dict[str, object]:
    by_slice: dict[str, list[Mapping[str, object]]] = defaultdict(list)
    for row in rows:
        by_slice[str(row.get("slice", "unknown"))].append(row)
    return {
        "overall": metric_block(
            rows,
            queries,
            qrels,
            k=k,
            resamples=resamples,
            seed=seed,
        ),
        "per_slice": {
            name: metric_block(
                items,
                queries,
                qrels,
                k=k,
                resamples=resamples,
                seed=seed,
            )
            for name, items in sorted(by_slice.items())
        },
    }
