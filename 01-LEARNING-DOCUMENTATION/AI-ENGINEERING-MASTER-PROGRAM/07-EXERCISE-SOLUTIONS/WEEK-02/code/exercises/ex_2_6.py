"""Solutions to Exercises 2.6.1 and 2.6.2: finding a feature in the data, and target encoding."""

from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler, TargetEncoder

import paths  # noqa: F401
from churn_data import (
    BASE_NUMERIC,
    CATEGORICAL,
    ENGINEERED,
    add_features,
    build_pipeline,
    load_customers,
    split,
)

CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
LESSON = BASE_NUMERIC + ENGINEERED


def churn_training_data() -> tuple[pd.DataFrame, pd.Series]:
    customers = load_customers()
    raw_train, _, y_train, _ = split(customers.drop(columns=["churned"]), customers["churned"])
    return raw_train, y_train


# Exercise 2.6.1 ---------------------------------------------------------------
def churn_by_usage(bins: list[float]) -> pd.DataFrame:
    """Training churn rate by interval of logins per active user."""
    raw_train, y_train = churn_training_data()
    usage = add_features(raw_train)["logins_per_active_user"]
    return (pd.DataFrame({"usage": pd.cut(usage, bins), "churned": y_train})
            .groupby("usage", observed=True)["churned"].agg(customers="size", churn_rate="mean"))


def with_ratios(df: pd.DataFrame) -> pd.DataFrame:
    """Lesson features plus two ratio ideas."""
    return add_features(df).assign(
        fee_per_seat=df["monthly_fee"] / df["seats"],
        tickets_per_active_user=df["support_tickets_90d"] / df["active_users"].clip(lower=1),
    )


def with_low_usage_at_most_2(df: pd.DataFrame) -> pd.DataFrame:
    """First attempt, read from the decile table: 2 or fewer logins per active user."""
    features = add_features(df)
    return features.assign(low_usage=(features["logins_per_active_user"] <= 2).astype(int))


def with_low_usage(df: pd.DataFrame) -> pd.DataFrame:
    """Refined threshold: strictly fewer than 2 logins per active user."""
    features = add_features(df)
    return features.assign(low_usage=(features["logins_per_active_user"] < 2).astype(int))


def compare_feature_sets() -> pd.DataFrame:
    """Fold scores of logistic regression with each feature set, on the same folds."""
    raw_train, y_train = churn_training_data()
    candidates = {
        "lesson features": (LESSON, add_features),
        "+ two ratios": (LESSON + ["fee_per_seat", "tickets_per_active_user"], with_ratios),
        "+ low_usage (<= 2)": (LESSON + ["low_usage"], with_low_usage_at_most_2),
        "+ low_usage (< 2)": (LESSON + ["low_usage"], with_low_usage),
    }
    return pd.DataFrame({
        name: cross_val_score(build_pipeline(numeric, LogisticRegression(max_iter=2000), features=function),
                              raw_train, y_train, cv=CV, scoring="roc_auc")
        for name, (numeric, function) in candidates.items()
    })


# Exercise 2.6.2 ---------------------------------------------------------------
def target_encoded_pipeline() -> Pipeline:
    """Lesson 2.6 pipeline with TargetEncoder (cross-fitted) instead of one-hot encoding."""
    preprocess = ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  StandardScaler()), LESSON),
        ("categorical", make_pipeline(SimpleImputer(strategy="constant", fill_value="missing"),
                                      TargetEncoder(), StandardScaler()), CATEGORICAL),
        ("flags", "passthrough", ["onboarding_completed"]),
    ])
    return make_pipeline(FunctionTransformer(add_features), preprocess,
                         LogisticRegression(max_iter=2000))


def compare_encodings() -> pd.DataFrame:
    raw_train, y_train = churn_training_data()
    rows = {}
    for name, pipeline in [("one-hot", build_pipeline(LESSON, LogisticRegression(max_iter=2000))),
                           ("target encoding", target_encoded_pipeline())]:
        scores = cross_val_score(pipeline, raw_train, y_train, cv=CV, scoring="roc_auc")
        inputs = len(pipeline.fit(raw_train, y_train)[1].get_feature_names_out())
        rows[name] = {"mean": scores.mean(), "std": scores.std(), "model inputs": inputs}
    return pd.DataFrame(rows).T


if __name__ == "__main__":
    pd.set_option("display.width", 120)
    print(churn_by_usage([-0.01, 0.99, 1.49, 1.99, 2.0, 2.49, 2.99, 3.5, 40]).round(3).to_string())
    scores = compare_feature_sets()
    print(scores.round(3).to_string())
    summary = pd.DataFrame({"mean": scores.mean(), "std": scores.std(ddof=0),
                            "folds improved": (scores.sub(scores["lesson features"], axis=0) > 0).sum()})
    print(summary.round(3).to_string())
    print(compare_encodings().round(3).to_string())
    raw_train, _ = churn_training_data()
    print("categories per column:", {c: raw_train[c].nunique() for c in CATEGORICAL})
