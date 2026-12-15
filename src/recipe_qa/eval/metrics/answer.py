"""Answer correctness rubric (0/1/2) and human score handling."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence

from .stats import summarize

CORRECTNESS_SCORES = (0, 1, 2)
SUPPORT_SCORES = (0, 1)


def _validate(score: object, allowed: Sequence[int], field: str) -> int:
    if isinstance(score, bool) or not isinstance(score, int):
        raise ValueError(f"{field} must be an int, got {type(score).__name__}")
    if score not in allowed:
        raise ValueError(f"{field} must be one of {tuple(allowed)}, got {score}")
    return score


def validate_correctness(score: object) -> int:
    return _validate(score, CORRECTNESS_SCORES, "correctness")


def validate_support(score: object) -> int:
    return _validate(score, SUPPORT_SCORES, "evidence_support")


def correctness_summary(
    scores: Sequence[int],
    *,
    resamples: int = 1000,
    seed: int = 0,
) -> dict[str, float | int | None]:
    values = [validate_correctness(score) for score in scores]
    summary = summarize(values, resamples=resamples, seed=seed)
    summary["count_0"] = sum(1 for value in values if value == 0)
    summary["count_1"] = sum(1 for value in values if value == 1)
    summary["count_2"] = sum(1 for value in values if value == 2)
    return summary


def support_summary(
    scores: Sequence[int],
    *,
    resamples: int = 1000,
    seed: int = 0,
) -> dict[str, float | int | None]:
    values = [validate_support(score) for score in scores]
    return summarize(values, resamples=resamples, seed=seed)


def build_score_template(
    items: Iterable[Mapping[str, object]],
    *,
    scorable: bool = True,
) -> list[dict[str, object]]:
    """Build a blank human score sheet from sampled answer items."""
    rows: list[dict[str, object]] = []
    for item in items:
        sample_id = item.get("sample_id")
        if sample_id is None:
            raise ValueError("score template item is missing sample_id")
        rows.append(
            {
                "sample_id": str(sample_id),
                "config_id": item.get("config_id"),
                "query_id": item.get("query_id"),
                "answer": item.get("answer", ""),
                "evidence": item.get("evidence", []),
                "correctness": None,
                "evidence_support": None,
                "notes": "",
                "scorable": scorable,
            }
        )
    return rows


def apply_scores(
    template: Sequence[Mapping[str, object]],
    scores: Sequence[Mapping[str, object]],
) -> list[dict[str, object]]:
    """Merge human scores into a template; every scored row must validate."""
    by_id = {str(row.get("sample_id")): row for row in scores}
    filled: list[dict[str, object]] = []
    for item in template:
        sample_id = str(item.get("sample_id"))
        update = by_id.get(sample_id)
        row = dict(item)
        if update is None:
            filled.append(row)
            continue
        if update.get("correctness") is not None:
            row["correctness"] = validate_correctness(update["correctness"])
        if update.get("evidence_support") is not None:
            row["evidence_support"] = validate_support(update["evidence_support"])
        row["notes"] = str(update.get("notes", row.get("notes", "")))
        filled.append(row)
    return filled


def aggregate_correctness(
    rows: Sequence[Mapping[str, object]],
    *,
    group_key: str = "config_id",
) -> dict[str, dict[str, float | int | None]]:
    """Aggregate correctness per group; unscored samples are excluded."""
    groups: dict[str, list[int]] = {}
    for row in rows:
        score = row.get("correctness")
        if score is None:
            continue
        name = str(row.get(group_key, "unknown"))
        groups.setdefault(name, []).append(validate_correctness(score))
    return {name: correctness_summary(values) for name, values in sorted(groups.items())}
