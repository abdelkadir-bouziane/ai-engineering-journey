"""Runnable code of 05-numpy-for-ai.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_05_numpy.py
"""

import numpy as np

np.set_printoptions(precision=3, suppress=True)

scores = np.array([4, 5, 3, 5])
times = np.array([12.5, 3.0, 45.0, 7.5])
features = np.zeros((1_000_000, 20), dtype=np.float32)

for name, arr in [("scores", scores), ("times", times), ("features", features)]:
    print(f"{name:<9} shape={arr.shape!s:<12} dtype={arr.dtype!s:<8} {arr.nbytes:>12,} bytes")

print("float64 would need", features.astype(np.float64).nbytes // 1_000_000, "MB instead of",
      features.nbytes // 1_000_000, "MB")

import time
from collections.abc import Callable

rng = np.random.default_rng(seed=0)
response_minutes = rng.lognormal(mean=3.2, sigma=0.8, size=2_000_000)
as_list = response_minutes.tolist()  # the same numbers as a plain Python list


def best_of_3(function: Callable[[], float]) -> float:
    """Fastest of three runs, in seconds: the run least disturbed by other programs."""
    timings = []
    for _ in range(3):
        start = time.perf_counter()
        function()
        timings.append(time.perf_counter() - start)
    return min(timings)


def overtime_loop() -> float:
    total = 0.0
    for value in as_list:
        if value > 60:
            total += value - 60
    return total


def overtime_vectorized() -> float:
    overtime = response_minutes - 60
    return float(overtime[overtime > 0].sum())


def squares_loop() -> float:
    total = 0.0
    for value in as_list:
        total += value * value
    return total


def squares_vectorized() -> float:
    return float(np.dot(response_minutes, response_minutes))


print("same results:", np.isclose(overtime_loop(), overtime_vectorized()),
      np.isclose(squares_loop(), squares_vectorized()))
print("masked sum: vectorized at least 2x faster:",
      best_of_3(overtime_loop) / best_of_3(overtime_vectorized) > 2)
print("sum of squares: vectorized at least 2x faster:",
      best_of_3(squares_loop) / best_of_3(squares_vectorized) > 2)

# 4 tickets x 3 metrics: first response (min), resolution (h), satisfaction
metrics = np.array([
    [12.0, 2.5, 5.0],
    [45.0, 10.0, 3.0],
    [3.0, 0.5, 5.0],
    [90.0, 30.0, 2.0],
])
print("shape:", metrics.shape)
print("mean per metric (axis=0):", metrics.mean(axis=0))
print("max per ticket  (axis=1):", metrics.max(axis=1))
print("slowest ticket index:", metrics[:, 0].argmax())
print("keepdims shape:", metrics.mean(axis=0, keepdims=True).shape)

data = np.arange(12).reshape(3, 4)
block = data[:2, 1:3]                 # basic slicing: a view
block[0, 0] = 99
print("original changed through the view:\n", data)
print("shares memory:", np.shares_memory(data, block))

selected = data[[0, 2]]               # fancy indexing: a copy
selected[0, 0] = -1
print("original unchanged by the copy:", data[0, 0], "| shares memory:", np.shares_memory(data, selected))

big = data[data > 5]                  # boolean mask: a copy, flattened to 1-D
print("values > 5:", big)

safe = data[:, 0].copy()              # explicit copy when you need independence
safe[:] = 0
print("first column still intact:", data[:, 0])

X = rng.normal(loc=[30.0, 10.0, 4.0], scale=[15.0, 5.0, 1.0], size=(1000, 3))

mean = X.mean(axis=0)                 # shape (3,)
std = X.std(axis=0)                   # shape (3,)
X_std = (X - mean) / std              # (1000, 3) with (3,) -> broadcast on every row
print("after standardization, mean:", X_std.mean(axis=0).round(3), "std:", X_std.std(axis=0).round(3))

predictions = rng.normal(size=1000)         # shape (1000,)
targets = rng.normal(size=(1000, 1))        # shape (1000, 1), e.g. a column from a 2-D table
errors = predictions - targets              # silently broadcasts to (1000, 1000)!
print("intended 1000 errors, got shape:", errors.shape)

errors_fixed = predictions - targets.ravel()  # or targets[:, 0]
assert errors_fixed.shape == predictions.shape, "shape bug"
print("fixed shape:", errors_fixed.shape)

batch_size, n_inputs, n_outputs = 4, 3, 2
inputs = rng.normal(size=(batch_size, n_inputs))     # 4 examples, 3 features each
weights = rng.normal(size=(n_inputs, n_outputs))     # learned parameters
bias = np.zeros(n_outputs)

outputs = inputs @ weights + bias                    # (4, 3) @ (3, 2) -> (4, 2), bias broadcast
print("outputs shape:", outputs.shape)

manual = sum(inputs[0, i] * weights[i, 0] for i in range(n_inputs)) + bias[0]
print("first output computed by hand matches:", np.isclose(manual, outputs[0, 0]))

dimension, n_docs = 8, 6
documents = rng.normal(size=(n_docs, dimension))
query = documents[2] + rng.normal(scale=0.1, size=dimension)   # a query close to document 2


def normalize(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / norms


similarities = normalize(documents) @ normalize(query)          # (6, 8) @ (8,) -> (6,)
top_k = np.argsort(similarities)[::-1][:3]
print("similarities:", similarities.round(3))
print("top 3 documents:", top_k, "scores:", similarities[top_k].round(3))

def split_indices(n: int, test_fraction: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    generator = np.random.default_rng(seed)
    shuffled = generator.permutation(n)
    n_test = int(n * test_fraction)
    return shuffled[n_test:], shuffled[:n_test]


train_a, test_a = split_indices(10, 0.3, seed=42)
train_b, test_b = split_indices(10, 0.3, seed=42)
train_c, test_c = split_indices(10, 0.3, seed=7)
print("test indices, seed 42:", test_a, "| again:", test_b, "| seed 7:", test_c)
print("same seed, same split:", np.array_equal(test_a, test_b))
print("no overlap:", np.intersect1d(train_a, test_a).size == 0)

import pandas as pd

minutes = pd.read_csv("data/support_tickets.csv")["first_response_minutes"].to_numpy()
p50, p90, p99 = np.percentile(minutes, [50, 90, 99])
print(f"n={minutes.size}  mean={minutes.mean():.1f}  median={p50:.1f}  p90={p90:.1f}  p99={p99:.1f}")

q1, q3 = np.percentile(minutes, [25, 75])
upper = q3 + 1.5 * (q3 - q1)
print(f"IQR rule: values above {upper:.1f} min are outliers -> {(minutes > upper).sum()} tickets")

log_minutes = np.log1p(minutes)
print(f"skew check: mean/median before={minutes.mean() / p50:.2f}, after log={log_minutes.mean() / np.median(log_minutes):.2f}")
