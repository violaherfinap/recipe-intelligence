"""Aggregate statistics with deterministic bootstrap confidence intervals."""

from __future__ import annotations

import random
import statistics
from collections.abc import Sequence

DEFAULT_RESAMPLES = 1000
DEFAULT_SEED = 0


def percentile(values: Sequence[float], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(float(value) for value in values)
    index = int(round(fraction * (len(ordered) - 1)))
    return ordered[index]


def bootstrap_ci(
    values: Sequence[float],
    *,
    level: float = 0.95,
    resamples: int = DEFAULT_RESAMPLES,
    seed: int = DEFAULT_SEED,
) -> tuple[float | None, float | None]:
    """Percentile bootstrap CI; deterministic for a fixed seed."""
    samples = [float(value) for value in values]
    if not samples:
        return None, None
    if resamples <= 0:
        raise ValueError("resamples must be positive")
    if not 0.0 < level < 1.0:
        raise ValueError("level must be between 0 and 1")

    rng = random.Random(seed)
    size = len(samples)
    means = sorted(
        sum(samples[rng.randrange(size)] for _ in range(size)) / size
        for _ in range(resamples)
    )
    tail = (1.0 - level) / 2.0
    low = means[int(tail * (resamples - 1))]
    high = means[int((1.0 - tail) * (resamples - 1))]
    return low, high


def summarize(
    values: Sequence[float],
    *,
    level: float = 0.95,
    resamples: int = DEFAULT_RESAMPLES,
    seed: int = DEFAULT_SEED,
) -> dict[str, float | int | None]:
    """Return n, mean, std, and bootstrap CI; n is always reported."""
    samples = [float(value) for value in values]
    n = len(samples)
    if n == 0:
        return {
            "n": 0,
            "mean": None,
            "std": None,
            "ci95_low": None,
            "ci95_high": None,
        }
    mean = sum(samples) / n
    std = statistics.stdev(samples) if n > 1 else 0.0
    low, high = bootstrap_ci(
        samples,
        level=level,
        resamples=resamples,
        seed=seed,
    )
    return {
        "n": n,
        "mean": mean,
        "std": std,
        "ci95_low": low,
        "ci95_high": high,
    }
