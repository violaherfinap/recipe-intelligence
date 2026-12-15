from __future__ import annotations

import pytest

from recipe_qa.eval.metrics.stats import bootstrap_ci, percentile, summarize


def test_percentile_nearest_rank() -> None:
    values = [1.0, 2.0, 3.0, 4.0]
    assert percentile(values, 0.0) == 1.0
    assert percentile(values, 0.5) == 3.0
    assert percentile(values, 1.0) == 4.0
    assert percentile([], 0.5) == 0.0


def test_summarize_reports_n_mean_std_and_ci() -> None:
    result = summarize([1.0, 2.0, 3.0], resamples=200, seed=1)
    assert result["n"] == 3
    assert result["mean"] == pytest.approx(2.0)
    assert result["std"] == pytest.approx(1.0)
    assert result["ci95_low"] is not None
    assert result["ci95_high"] is not None
    assert result["ci95_low"] <= result["mean"] <= result["ci95_high"]


def test_summarize_empty_keeps_n_and_nulls() -> None:
    result = summarize([])
    assert result == {
        "n": 0,
        "mean": None,
        "std": None,
        "ci95_low": None,
        "ci95_high": None,
    }


def test_bootstrap_is_deterministic_for_seed() -> None:
    values = [0.0, 1.0, 1.0, 0.0, 1.0]
    assert bootstrap_ci(values, seed=7) == bootstrap_ci(values, seed=7)


def test_bootstrap_rejects_bad_options() -> None:
    with pytest.raises(ValueError):
        bootstrap_ci([1.0], resamples=0)
    with pytest.raises(ValueError):
        bootstrap_ci([1.0], level=1.0)
