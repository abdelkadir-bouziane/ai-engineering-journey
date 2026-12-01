"""Week 2 assessment, Part C: the corrected churn script (reference answer).

Run from this folder with the week's environment:
    uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" python fixed_churn.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, make_scorer, roc_auc_score
from sklearn.model_selection import (
    GridSearchCV,
    StratifiedKFold,
    TunedThresholdClassifierCV,
    cross_val_score,
    train_test_split,
)
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

WEEK_CODE = Path(__file__).resolve().parents[4] / "01-PHASE-1-AI-FOUNDATIONS" / "WEEK-02-MACHINE-LEARNING" / "code"
sys.path.insert(0, str(WEEK_CODE))
from churn_data import load_customers  # after the sys.path change above

REFERENCE_DATE = pd.Timestamp("2026-07-01")
NUMERIC = ["seats", "monthly_fee", "active_users", "logins_30d", "features_used", "last_login_days_ago",
           "support_tickets_90d", "avg_first_response_min", "satisfaction_score", "payment_failures_12m",
           "tenure_months"]
CATEGORICAL = ["plan", "billing_cycle", "country", "industry"]
FLAGS = ["onboarding_completed"]
EXCLUDED = ["customer_id", "retention_offer_sent", "signup_date"]  # identifier, leakage, raw date
CALL_COST, CUSTOMER_VALUE, SAVE_RATE = 5.0, 500.0, 0.2


def load_features() -> tuple[pd.DataFrame, pd.Series]:
    df = load_customers()
    X = df.assign(tenure_months=(REFERENCE_DATE - df["signup_date"]).dt.days / 30.44)
    return X.drop(columns=[*EXCLUDED, "churned"]), df["churned"]


def build_pipeline(C: float = 1.0) -> Pipeline:
    preprocess = ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()),
         NUMERIC),
        ("categorical", make_pipeline(SimpleImputer(strategy="constant", fill_value="missing"),
                                      OneHotEncoder(handle_unknown="ignore")), CATEGORICAL),
        ("flags", "passthrough", FLAGS),
    ])
    return make_pipeline(preprocess, LogisticRegression(C=C, max_iter=2000))


def profit(y_true, y_pred) -> float:
    flagged = y_pred == 1
    return (flagged & (y_true == 1)).sum() * SAVE_RATE * CUSTOMER_VALUE - flagged.sum() * CALL_COST


def main() -> None:
    X, y = load_features()
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=1)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)

    search = GridSearchCV(build_pipeline(), {"logisticregression__C": [0.01, 0.1, 1, 10, 100]},
                          cv=cv, scoring="roc_auc").fit(X_train, y_train)
    baseline = cross_val_score(DummyClassifier(strategy="prior"), X_train, y_train, cv=cv, scoring="roc_auc")
    print(f"{len(X.columns)} input columns; baseline CV ROC AUC {baseline.mean():.3f}")
    for c, mean, std in zip(search.cv_results_["param_logisticregression__C"],
                            search.cv_results_["mean_test_score"], search.cv_results_["std_test_score"], strict=True):
        print(f"  C = {c:<6} CV ROC AUC {mean:.3f} +/- {std:.3f}")

    model = TunedThresholdClassifierCV(search.best_estimator_, scoring=make_scorer(profit), cv=cv)
    model.fit(X_train, y_train)
    proba = model.predict_proba(X_test)[:, 1]
    flagged = model.predict(X_test)
    print(f"chosen C = {search.best_params_['logisticregression__C']}, threshold = {model.best_threshold_:.3f}")
    print(f"test ROC AUC {roc_auc_score(y_test, proba):.3f}, average precision "
          f"{average_precision_score(y_test, proba):.3f} (churn rate {y_test.mean():.3f})")
    print(f"flagged {flagged.sum()} of {len(y_test)} customers, expected profit {profit(y_test, flagged):,.0f} EUR")


if __name__ == "__main__":
    main()
