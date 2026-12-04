from __future__ import annotations

import math

from tools.fairness_audit import hhi, js_divergence


def test_hhi_of_uniform_distribution():
    distribution = {"a": 0.25, "b": 0.25, "c": 0.25, "d": 0.25}
    assert math.isclose(hhi(distribution), 0.25)


def test_hhi_of_concentrated_distribution():
    assert math.isclose(hhi({"a": 1.0}), 1.0)


def test_js_divergence_zero_for_identical_distributions():
    distribution = {"a": 0.5, "b": 0.5}
    assert math.isclose(js_divergence(distribution, distribution), 0.0, abs_tol=1e-12)


def test_js_divergence_is_bounded_and_positive():
    value = js_divergence({"a": 1.0}, {"b": 1.0})
    assert 0.0 <= value <= 1.0
    assert value > 0.0


def test_js_divergence_handles_empty_distribution():
    assert js_divergence({}, {}) == 0.0
