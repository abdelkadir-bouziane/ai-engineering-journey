"""Solutions to Exercises 2.3.1 and 2.3.2: metrics by hand and a readable tree."""

from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeClassifier, export_text

import paths  # noqa: F401  (makes churn_data importable)
from churn_data import load_customers, prepare, split


# Exercise 2.3.1 ---------------------------------------------------------------
def confusion_counts(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, int]:
    """TP, FP, FN, TN for binary labels (1 = positive), computed with NumPy only."""
    actual = np.asarray(y_true).astype(bool)
    predicted = np.asarray(y_pred).astype(bool)
    if actual.shape != predicted.shape:
        raise ValueError(f"shapes differ: {actual.shape} and {predicted.shape}")
    return {"TP": int(np.sum(actual & predicted)), "FP": int(np.sum(~actual & predicted)),
            "FN": int(np.sum(actual & ~predicted)), "TN": int(np.sum(~actual & ~predicted))}


def metrics_from_counts(TP: int, FP: int, FN: int, TN: int) -> dict[str, float]:
    """Accuracy, precision, recall and F1. An undefined ratio (0 / 0) is reported as 0.0,
    the same convention as scikit-learn's zero_division=0."""
    def ratio(numerator: int, denominator: int) -> float:
        return numerator / denominator if denominator else 0.0

    precision, recall = ratio(TP, TP + FP), ratio(TP, TP + FN)
    return {"accuracy": ratio(TP + TN, TP + FP + FN + TN), "precision": precision,
            "recall": recall, "f1": ratio(2 * precision * recall, precision + recall)}


# Exercise 2.3.2 ---------------------------------------------------------------
def readable_tree() -> tuple[str, pd.DataFrame]:
    """A depth-2 tree for the retention team: its rules, and the test churn rate per leaf."""
    customers = load_customers()
    X_train, X_test, y_train, y_test = split(prepare(customers), customers["churned"])
    tree = make_pipeline(SimpleImputer(strategy="median"),
                         DecisionTreeClassifier(max_depth=2, random_state=42)).fit(X_train, y_train)
    rules = export_text(tree[-1], feature_names=list(X_train.columns))
    leaves = tree[-1].apply(tree[0].transform(X_test))
    per_leaf = (pd.DataFrame({"leaf": leaves, "churned": y_test.to_numpy()})
                .groupby("leaf")["churned"].agg(customers="size", churn_rate="mean"))
    return rules, per_leaf


if __name__ == "__main__":
    print(metrics_from_counts(TP=70, FP=80, FN=30, TN=820))
    rules, per_leaf = readable_tree()
    print(rules)
    print(per_leaf.round(3).to_string())
