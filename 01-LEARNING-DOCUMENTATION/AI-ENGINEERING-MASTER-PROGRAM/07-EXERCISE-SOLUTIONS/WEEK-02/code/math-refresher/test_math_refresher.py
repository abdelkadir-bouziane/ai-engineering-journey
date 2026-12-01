"""Tests: the numbers of Chapter 4 and of the refresher exercises."""

import numpy as np
import pytest

import math_refresher as m


def test_vectors() -> None:
    a, b = np.array([3.0, 4.0]), np.array([1.0, 1.0])
    assert np.linalg.norm(a) == 5.0
    assert m.cosine_similarity(a, b) == pytest.approx(7 / (5 * np.sqrt(2)))
    assert m.normalize(a) @ m.normalize(b) == pytest.approx(m.cosine_similarity(a, b))
    assert np.array([1, 2, 3]) @ np.array([4, 5, 6]) == 32  # Chapter 4, section 4.2


def test_derivatives_and_chain_rule() -> None:
    assert m.numerical_derivative(lambda x: x**3 - 2 * x, 2.0) == pytest.approx(10.0, abs=1e-6)
    assert m.numerical_gradient(lambda v: v[0] ** 2 + 3 * v[1] ** 2, np.array([1.0, 2.0])) == pytest.approx([2.0, 12.0])
    assert m.numerical_derivative(lambda x: (3 * x + 1) ** 2, 1.0) == pytest.approx(24.0)  # Chapter 4, section 4.6
    assert m.numerical_derivative(lambda x: float(m.sigmoid(2 * x)), 0.0) == pytest.approx(0.5)


def test_gradient_descent_matches_chapter_4() -> None:
    path = m.gradient_descent_1d(0.0, 0.1, 4)
    assert [round(v, 2) for v in path] == [0.0, 0.6, 1.08, 1.46, 1.77]
    assert m.steps_to_tolerance(0.0, 0.1) == 26
    assert m.gradient_descent_1d(0.0, 1.0, 2) == [0.0, 6.0, 0.0]  # oscillates forever
    assert abs(m.gradient_descent_1d(0.0, 1.1, 10)[-1] - 3) > 10  # diverges


def test_linear_regression_by_gradient_descent() -> None:
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 2))
    y = X @ np.array([1.5, -2.0]) + 0.5 + rng.normal(scale=0.1, size=200)
    w, b = m.fit_linear_gd(X, y)
    exact = np.linalg.lstsq(np.c_[X, np.ones(200)], y, rcond=None)[0]
    assert np.allclose([*w, b], exact, atol=1e-6)


def test_bayes_matches_chapter_4() -> None:
    assert m.precision_from_rates(0.001, 0.99, 0.01) == pytest.approx(99 / 1098)
    assert m.precision_from_rates(0.01, 0.99, 0.01) == pytest.approx(0.5)


def test_sampling_variability_matches_chapter_4() -> None:
    low, high = m.accuracy_interval(0.9, 100)
    assert (round(low, 2), round(high, 2)) == (0.84, 0.96)
    low, high = m.accuracy_interval(0.9, 10_000)
    assert high - low < 0.02
    assert m.simulated_accuracies(0.9, 100, 10_000).std() == pytest.approx(0.03, abs=0.002)


def test_losses_and_softmax() -> None:
    assert m.binary_cross_entropy(0.9, 1) == pytest.approx(0.105, abs=0.001)
    assert m.binary_cross_entropy(0.1, 1) == pytest.approx(2.303, abs=0.001)
    assert m.binary_cross_entropy(0.001, 1) == pytest.approx(6.908, abs=0.001)
    probabilities = m.softmax(np.array([1000.0, 1001.0]))
    assert np.isfinite(probabilities).all() and probabilities.sum() == pytest.approx(1.0)
    assert probabilities[1] == pytest.approx(1 / (1 + np.exp(-1)))
