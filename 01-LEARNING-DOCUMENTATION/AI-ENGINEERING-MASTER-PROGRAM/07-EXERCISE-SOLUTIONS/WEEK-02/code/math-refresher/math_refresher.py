"""Solutions to the mathematics refresher exercises (09-REFERENCE-MATERIAL), with NumPy."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
from numpy.typing import NDArray

Array = NDArray[np.float64]


# M1, M2: vectors ----------------------------------------------------------------
def cosine_similarity(a: Array, b: Array) -> float:
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def normalize(v: Array) -> Array:
    return v / np.linalg.norm(v)


# M5, M6, M7: derivatives -----------------------------------------------------------
def numerical_derivative(f: Callable[[float], float], x: float, h: float = 1e-5) -> float:
    """Central difference: the slope between x - h and x + h."""
    return (f(x + h) - f(x - h)) / (2 * h)


def numerical_gradient(f: Callable[[Array], float], w: Array, h: float = 1e-5) -> Array:
    gradient = np.zeros_like(w, dtype=float)
    for i in range(w.size):
        step = np.zeros_like(w, dtype=float)
        step[i] = h
        gradient[i] = (f(w + step) - f(w - step)) / (2 * h)
    return gradient


def sigmoid(z: Array | float) -> Array | float:
    return 1 / (1 + np.exp(-z))


# M8: gradient descent on f(w) = (w - 3)^2 ---------------------------------------
def gradient_descent_1d(start: float, learning_rate: float, steps: int) -> list[float]:
    """Positions of w after each step (the first element is the start)."""
    path = [start]
    for _ in range(steps):
        w = path[-1]
        path.append(w - learning_rate * 2 * (w - 3))
    return path


def steps_to_tolerance(start: float, learning_rate: float, tolerance: float = 0.01, limit: int = 10_000) -> int:
    w = start
    for step in range(1, limit + 1):
        w = w - learning_rate * 2 * (w - 3)
        if abs(w - 3) < tolerance:
            return step
    raise RuntimeError("did not converge")


# M9: linear regression with gradient descent ----------------------------------------
def fit_linear_gd(X: Array, y: Array, learning_rate: float = 0.1, steps: int = 2000) -> tuple[Array, float]:
    """Minimize the mean squared error of X @ w + b with batch gradient descent."""
    n, d = X.shape
    w, b = np.zeros(d), 0.0
    for _ in range(steps):
        error = X @ w + b - y                  # (n,)
        w -= learning_rate * 2 / n * (X.T @ error)
        b -= learning_rate * 2 / n * error.sum()
    return w, b


# M10: Bayes ---------------------------------------------------------------------------
def precision_from_rates(base_rate: float, recall: float, false_positive_rate: float) -> float:
    """P(positive | flagged) by Bayes' theorem."""
    flagged_positive = recall * base_rate
    flagged_negative = false_positive_rate * (1 - base_rate)
    return flagged_positive / (flagged_positive + flagged_negative)


# M11: sampling variability ----------------------------------------------------------
def accuracy_interval(accuracy: float, n: int) -> tuple[float, float]:
    """Approximate 95% interval: accuracy plus or minus two standard errors."""
    standard_error = np.sqrt(accuracy * (1 - accuracy) / n)
    return accuracy - 2 * standard_error, accuracy + 2 * standard_error


def simulated_accuracies(true_accuracy: float, n: int, repeats: int, seed: int = 0) -> Array:
    rng = np.random.default_rng(seed)
    return rng.binomial(n, true_accuracy, size=repeats) / n


# M12: losses and probabilities --------------------------------------------------------
def binary_cross_entropy(p: float, label: int) -> float:
    return float(-np.log(p) if label == 1 else -np.log(1 - p))


def softmax(logits: Array) -> Array:
    """Numerically stable: subtracting the maximum does not change the result."""
    shifted = logits - np.max(logits)
    exp = np.exp(shifted)
    return exp / exp.sum()


if __name__ == "__main__":
    a, b = np.array([3.0, 4.0]), np.array([1.0, 1.0])
    print("M1 lengths", np.linalg.norm(a), round(float(np.linalg.norm(b)), 3),
          "distance", round(float(np.linalg.norm(a - b)), 3))
    print("M2 dot", a @ b, "cosine", round(cosine_similarity(a, b), 3),
          "dot of normalized", round(float(normalize(a) @ normalize(b)), 3))
    X = np.array([[50.0, 2.0], [80.0, 3.0], [120.0, 4.0]])
    w, bias = np.array([2_000.0, 10_000.0]), 30_000.0
    print("M3 predictions", X @ w + bias)
    print("M4 shape", (np.ones((32, 768)) @ np.ones((768, 3072))).shape, "multiply-adds", 32 * 768 * 3072)
    print("M5 derivative of x^3 - 2x at 2:", round(numerical_derivative(lambda x: x**3 - 2 * x, 2.0), 6))
    print("M6 gradient at (1, 2):", numerical_gradient(lambda v: v[0] ** 2 + 3 * v[1] ** 2, np.array([1.0, 2.0])).round(6))
    print("M7 chain rule at x=1:", round(numerical_derivative(lambda x: (3 * x + 1) ** 2, 1.0), 6),
          "| d sigmoid(2x)/dx at 0:", round(numerical_derivative(lambda x: float(sigmoid(2 * x)), 0.0), 6))
    print("M8 path", [round(v, 2) for v in gradient_descent_1d(0.0, 0.1, 4)],
          "steps to 0.01:", steps_to_tolerance(0.0, 0.1),
          "| lr 1.0:", [round(v, 2) for v in gradient_descent_1d(0.0, 1.0, 4)],
          "| lr 1.1:", [round(v, 2) for v in gradient_descent_1d(0.0, 1.1, 4)])
    rng = np.random.default_rng(0)
    X9 = rng.normal(size=(200, 2))
    y9 = X9 @ np.array([1.5, -2.0]) + 0.5 + rng.normal(scale=0.1, size=200)
    w9, b9 = fit_linear_gd(X9, y9)
    exact = np.linalg.lstsq(np.c_[X9, np.ones(200)], y9, rcond=None)[0]
    print("M9 gradient descent", w9.round(4), round(b9, 4), "| least squares", exact.round(4))
    print("M10 fraud precision", round(precision_from_rates(0.001, 0.99, 0.01), 3),
          "| base rate 1%:", round(precision_from_rates(0.01, 0.99, 0.01), 3))
    low, high = accuracy_interval(0.9, 100)
    sims = simulated_accuracies(0.9, 100, 10_000)
    print(f"M11 n=100: {low:.3f} to {high:.3f}; simulated 2.5%-97.5%: {np.percentile(sims, [2.5, 97.5])}",
          f"| n=10,000: +/- {2 * np.sqrt(0.09 / 10_000):.4f}")
    print("M12 losses", [round(binary_cross_entropy(p, 1), 3) for p in (0.9, 0.1, 0.001)],
          "softmax", softmax(np.array([2.0, 1.0, 0.1])).round(3),
          "large logits", softmax(np.array([1000.0, 1001.0])).round(3))
