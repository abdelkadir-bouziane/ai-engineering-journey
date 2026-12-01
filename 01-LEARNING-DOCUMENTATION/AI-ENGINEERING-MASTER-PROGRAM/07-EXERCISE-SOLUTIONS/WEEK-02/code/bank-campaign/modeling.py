"""Pipelines and metrics for the bank campaign mini-project."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from bank_data import CLIENT_CATEGORICAL, CLIENT_NUMERIC, CONTEXT

NUMERIC = CLIENT_NUMERIC + CONTEXT
CATEGORICAL = CLIENT_CATEGORICAL + ["month"]


def preprocessing(numeric: list[str], categorical: list[str]) -> ColumnTransformer:
    return ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  StandardScaler()), numeric),
        ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical),
    ])


def logistic(numeric: list[str] = NUMERIC, categorical: list[str] = CATEGORICAL) -> Pipeline:
    return make_pipeline(preprocessing(numeric, categorical), LogisticRegression(max_iter=3000))


def boosting(numeric: list[str] = NUMERIC, categorical: list[str] = CATEGORICAL, **settings) -> Pipeline:
    defaults = {"learning_rate": 0.05, "max_iter": 1000, "early_stopping": True,
                "validation_fraction": 0.15, "n_iter_no_change": 30, "random_state": 42}
    model = HistGradientBoostingClassifier(**(defaults | settings))
    return make_pipeline(preprocessing(numeric, categorical), model)


def precision_at_k(y_true: ArrayLike, scores: ArrayLike, k: int) -> float:
    labels, scores = np.asarray(y_true), np.asarray(scores)
    if not 1 <= k <= len(scores):
        raise ValueError(f"k must be between 1 and {len(scores)}, got {k}")
    return float(labels[np.argsort(-scores, kind="stable")[:k]].mean())


def precision_at_top_share(y_true: ArrayLike, scores: ArrayLike, share: float = 0.1) -> float:
    return precision_at_k(y_true, scores, max(1, round(share * len(np.asarray(scores)))))


def within_period(y_true: ArrayLike, scores: ArrayLike, periods: ArrayLike,
                  metric: Callable[[np.ndarray, np.ndarray], float], min_rows: int = 100) -> tuple[float, int]:
    """Apply `metric` inside each period (month) and average, weighted by period size.

    Periods with fewer than `min_rows` rows or a single class are skipped.
    Returns the weighted mean and the number of periods used."""
    frame = pd.DataFrame({"y": np.asarray(y_true), "score": np.asarray(scores),
                          "period": np.asarray(periods)})
    sizes, values = [], []
    for _, group in frame.groupby("period"):
        if len(group) >= min_rows and group["y"].nunique() == 2:
            sizes.append(len(group))
            values.append(metric(group["y"].to_numpy(), group["score"].to_numpy()))
    if not sizes:
        raise ValueError("no period has enough rows with both classes")
    return float(np.average(values, weights=sizes)), len(sizes)


def within_period_auc(y_true: ArrayLike, scores: ArrayLike, periods: ArrayLike,
                      min_rows: int = 100) -> tuple[float, int]:
    """ROC AUC inside each month: how well the model ranks clients called in the same month,
    which is the decision the marketing team makes."""
    return within_period(y_true, scores, periods, roc_auc_score, min_rows)


def lift_at_top_share(y_true: ArrayLike, scores: ArrayLike, share: float = 0.1) -> float:
    """Precision in the top share divided by the overall positive rate."""
    return precision_at_top_share(y_true, scores, share) / float(np.mean(y_true))
