"""Solutions to Exercises 2.7.1 to 2.7.3: precision at k, tuning C, nested cross-validation."""

from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike
from scipy.stats import loguniform, randint
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import make_scorer
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline

import paths  # noqa: F401
from churn_data import BASE_NUMERIC, ENGINEERED, build_pipeline, load_customers, split

CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
FEATURES = BASE_NUMERIC + ENGINEERED
SPACE = {
    "histgradientboostingclassifier__learning_rate": loguniform(0.01, 0.3),
    "histgradientboostingclassifier__max_leaf_nodes": randint(4, 64),
    "histgradientboostingclassifier__min_samples_leaf": randint(10, 200),
    "histgradientboostingclassifier__l2_regularization": loguniform(1e-3, 10),
}


def churn_training_data() -> tuple[pd.DataFrame, pd.Series]:
    customers = load_customers()
    raw_train, _, y_train, _ = split(customers.drop(columns=["churned"]), customers["churned"])
    return raw_train, y_train


def logistic(C: float = 1.0) -> Pipeline:
    return build_pipeline(FEATURES, LogisticRegression(C=C, max_iter=2000))


def boosting_search(n_iter: int = 25, cv: StratifiedKFold = CV) -> RandomizedSearchCV:
    """The random search of Lesson 2.7, Step 3 (not fitted)."""
    boosting = build_pipeline(FEATURES, HistGradientBoostingClassifier(
        learning_rate=0.05, max_leaf_nodes=15, max_iter=1000, early_stopping=True,
        validation_fraction=0.15, n_iter_no_change=30, random_state=42))
    return RandomizedSearchCV(boosting, SPACE, n_iter=n_iter, cv=cv, scoring="roc_auc",
                              random_state=0, n_jobs=-1)


# Exercise 2.7.1 ---------------------------------------------------------------
def precision_at_k(y_true: ArrayLike, scores: ArrayLike, k: int) -> float:
    """Share of positives among the k highest scores (ties broken by position)."""
    labels, scores = np.asarray(y_true), np.asarray(scores)
    if not 1 <= k <= len(scores):
        raise ValueError(f"k must be between 1 and {len(scores)}, got {k}")
    top = np.argsort(-scores, kind="stable")[:k]
    return float(labels[top].mean())


def precision_at_top_share(y_true: ArrayLike, scores: ArrayLike, share: float = 0.1) -> float:
    """precision_at_k with k as a share of the evaluated customers (works for any fold size)."""
    return precision_at_k(y_true, scores, max(1, round(share * len(np.asarray(scores)))))


PRECISION_AT_10_PERCENT = make_scorer(precision_at_top_share, response_method="predict_proba",
                                      share=0.1)


def compare_at_10_percent() -> pd.DataFrame:
    raw_train, y_train = churn_training_data()
    tuned = boosting_search().fit(raw_train, y_train).best_estimator_
    return pd.DataFrame({
        name: cross_val_score(model, raw_train, y_train, cv=CV, scoring=PRECISION_AT_10_PERCENT)
        for name, model in [("logistic regression", logistic()), ("tuned boosting", tuned)]
    })


# Exercise 2.7.2 ---------------------------------------------------------------
def tune_logistic_c() -> RandomizedSearchCV:
    raw_train, y_train = churn_training_data()
    search = RandomizedSearchCV(logistic(), {"logisticregression__C": loguniform(1e-3, 1e2)},
                                n_iter=20, cv=CV, scoring="roc_auc", random_state=0, n_jobs=-1)
    return search.fit(raw_train, y_train)


# Exercise 2.7.3 ---------------------------------------------------------------
def nested_cv(n_iter: int = 10) -> tuple[float, np.ndarray]:
    """Best score of a search on all training data, and the nested estimate of the procedure."""
    raw_train, y_train = churn_training_data()
    flat = boosting_search(n_iter=n_iter).fit(raw_train, y_train)
    outer = StratifiedKFold(n_splits=5, shuffle=True, random_state=1)
    nested = cross_val_score(boosting_search(n_iter=n_iter), raw_train, y_train, cv=outer,
                             scoring="roc_auc")
    return flat.best_score_, nested


if __name__ == "__main__":
    print("precision at 3 (example):", precision_at_k([1, 0, 1, 0, 0], [0.9, 0.8, 0.7, 0.2, 0.1], 3))
    scores = compare_at_10_percent()
    print(scores.round(3).to_string())
    difference = scores["tuned boosting"] - scores["logistic regression"]
    print("mean:", scores.mean().round(3).to_dict(), "| difference per fold:",
          difference.round(3).tolist())
    search = tune_logistic_c()
    results = pd.DataFrame(search.cv_results_).sort_values("param_logisticregression__C")
    print(results[["param_logisticregression__C", "mean_test_score", "std_test_score"]]
          .round(4).to_string(index=False))
    print("best C:", round(search.best_params_["logisticregression__C"], 3),
          "score:", round(search.best_score_, 4))
    best, nested = nested_cv()
    print(f"best score of a 10-trial search: {best:.3f}")
    print(f"nested estimate of the procedure: {nested.mean():.3f} +/- {nested.std():.3f}  {np.round(nested, 3)}")
