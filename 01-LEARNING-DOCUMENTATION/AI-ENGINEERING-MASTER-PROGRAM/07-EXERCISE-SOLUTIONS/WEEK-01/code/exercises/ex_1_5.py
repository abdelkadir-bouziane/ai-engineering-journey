"""Solutions to Exercises 1.5.1 to 1.5.3 (all vectorized: no Python loops over data)."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


# Exercise 1.5.1 ---------------------------------------------------------------
def top_k_similar(
    queries: NDArray[np.float64], docs: NDArray[np.float64], k: int
) -> tuple[NDArray[np.intp], NDArray[np.float64]]:
    """For each query (q, d), the indices and cosine scores of the k most similar docs (n, d)."""
    if queries.ndim != 2 or docs.ndim != 2 or queries.shape[1] != docs.shape[1]:
        raise ValueError(f"incompatible shapes {queries.shape} and {docs.shape}")
    k = min(k, docs.shape[0])
    q = queries / np.linalg.norm(queries, axis=1, keepdims=True)
    d = docs / np.linalg.norm(docs, axis=1, keepdims=True)
    scores = q @ d.T                                              # (q, n)
    candidates = np.argpartition(-scores, k - 1, axis=1)[:, :k]   # unordered top k
    candidate_scores = np.take_along_axis(scores, candidates, axis=1)
    order = np.argsort(-candidate_scores, axis=1)                 # sort only k items
    indices = np.take_along_axis(candidates, order, axis=1)
    return indices, np.take_along_axis(scores, indices, axis=1)


# Exercise 1.5.2 ---------------------------------------------------------------
def min_max_scale(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Scale each column to [0, 1]; constant columns become 0 instead of dividing by zero."""
    low, high = x.min(axis=0), x.max(axis=0)
    span = np.where(high > low, high - low, 1.0)
    return (x - low) / span


def standardize(x: NDArray[np.float64]) -> NDArray[np.float64]:
    """Zero mean and unit standard deviation per column; constant columns become 0."""
    std = x.std(axis=0)
    return (x - x.mean(axis=0)) / np.where(std > 0, std, 1.0)


# Exercise 1.5.3 ---------------------------------------------------------------
def one_hot(labels: NDArray[np.intp], n_classes: int) -> NDArray[np.float64]:
    return (labels[:, None] == np.arange(n_classes)[None, :]).astype(np.float64)


def confusion_matrix(
    y_true: NDArray[np.intp], y_pred: NDArray[np.intp], n_classes: int
) -> NDArray[np.int64]:
    """Rows are true classes, columns are predicted classes."""
    matrix = np.zeros((n_classes, n_classes), dtype=np.int64)
    np.add.at(matrix, (y_true, y_pred), 1)
    return matrix
