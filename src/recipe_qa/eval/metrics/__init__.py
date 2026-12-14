"""Retrieval, claim, and final-run metrics for benchmark evaluation."""

from .answer import (
    correctness_summary,
    validate_correctness,
    validate_support,
)
from .citations import evaluate_citations
from .claims import (
    VERDICT_LABELS,
    citation_precision,
    citation_recall,
    macro_f1,
    unsupported_claim_rate,
)
from .coverage import (
    doc_recall_at_k,
    judged_rate_at_k,
    split_coverage_at_k,
    unjudged_test_rate_at_k,
)
from .evidence import evaluate_evidence
from .retrieval import evaluate_retrieval, mrr_at_k, ndcg_at_k, recall_at_k
from .run import compute_metrics, filter_qrels, load_qrels, metric_block
from .stats import bootstrap_ci, percentile, summarize
from .temporal import evaluate_temporal

__all__ = [
    "VERDICT_LABELS",
    "bootstrap_ci",
    "citation_precision",
    "citation_recall",
    "compute_metrics",
    "correctness_summary",
    "doc_recall_at_k",
    "evaluate_citations",
    "evaluate_evidence",
    "evaluate_retrieval",
    "evaluate_temporal",
    "filter_qrels",
    "judged_rate_at_k",
    "load_qrels",
    "macro_f1",
    "metric_block",
    "mrr_at_k",
    "ndcg_at_k",
    "percentile",
    "recall_at_k",
    "split_coverage_at_k",
    "summarize",
    "unjudged_test_rate_at_k",
    "unsupported_claim_rate",
    "validate_correctness",
    "validate_support",
]
