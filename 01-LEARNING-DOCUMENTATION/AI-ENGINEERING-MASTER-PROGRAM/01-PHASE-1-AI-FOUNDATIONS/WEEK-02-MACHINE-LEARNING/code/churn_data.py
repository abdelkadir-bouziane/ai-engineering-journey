"""Shared helpers for the churn lessons (2.4 to 2.7): loading, features and the standard split.

Lesson 2.3 builds `prepare` step by step and Lesson 2.6 builds `add_features` and
`build_pipeline`; other lessons import them from here so that every lesson uses
exactly the same features, the same pipeline and the same train/test split.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

DATA = Path(__file__).resolve().parent / "data" / "customers.csv"
REFERENCE_DATE = pd.Timestamp("2026-07-01")
CATEGORICAL = ["plan", "billing_cycle", "country", "industry"]
LEAKY = ["retention_offer_sent"]  # set when a customer clicks "cancel": never a feature
IDENTIFIERS = ["customer_id"]
BASE_NUMERIC = ["seats", "monthly_fee", "active_users", "logins_30d", "features_used",
                "last_login_days_ago", "support_tickets_90d", "avg_first_response_min",
                "satisfaction_score", "payment_failures_12m", "tenure_months"]
ENGINEERED = ["logins_per_active_user", "active_share", "new_without_onboarding",
              "unhappy_heavy_support", "inactive_two_weeks"]

# Business assumptions of the retention campaign (Lesson 2.3, Step 4)
CALL_COST = 5.0          # euros per retention call
CUSTOMER_VALUE = 500.0   # euros lost when a customer churns
SAVE_RATE = 0.2          # share of called churners who stay


def load_customers() -> pd.DataFrame:
    return pd.read_csv(DATA, parse_dates=["signup_date"])


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Numerical features available on the reference date (no leakage, no identifiers)."""
    return pd.DataFrame({
        "tenure_months": (REFERENCE_DATE - df["signup_date"]).dt.days / 30.44,
        "is_monthly": (df["billing_cycle"] == "monthly").astype(int),
        "is_enterprise": (df["plan"] == "enterprise").astype(int),
        "seats": df["seats"],
        "monthly_fee": df["monthly_fee"],
        "active_users": df["active_users"],
        "logins_30d": df["logins_30d"],
        "features_used": df["features_used"],
        "last_login_days_ago": df["last_login_days_ago"],
        "onboarding_completed": df["onboarding_completed"].astype(int),
        "support_tickets_90d": df["support_tickets_90d"],
        "avg_first_response_min": df["avg_first_response_min"],
        "satisfaction_score": df["satisfaction_score"],
        "payment_failures_12m": df["payment_failures_12m"],
    })


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Engineered features of Lesson 2.6. Kept in this module so that saved pipelines
    that use it can be loaded by any program (joblib stores functions by reference)."""
    tenure = (REFERENCE_DATE - df["signup_date"]).dt.days / 30.44
    return df.assign(
        tenure_months=tenure,
        logins_per_active_user=df["logins_30d"] / df["active_users"].clip(lower=1),
        active_share=df["active_users"] / df["seats"],
        new_without_onboarding=((tenure < 3) & ~df["onboarding_completed"]).astype(int),
        unhappy_heavy_support=((df["support_tickets_90d"] >= 3) & (df["satisfaction_score"] <= 2)).astype(int),
        inactive_two_weeks=(df["last_login_days_ago"] > 14).astype(int),
    )


def build_pipeline(numeric: list[str], model, features=add_features) -> Pipeline:
    """The pipeline of Lesson 2.6, Step 3: raw customers in, predictions out.

    `features` is the feature function applied first; the exercises replace it with
    extended versions. Like `add_features`, it must be defined in an importable module."""
    preprocess = ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  StandardScaler()), numeric),
        ("categorical", make_pipeline(SimpleImputer(strategy="constant", fill_value="missing"),
                                      OneHotEncoder(handle_unknown="ignore", min_frequency=20)),
         CATEGORICAL),
        ("flags", "passthrough", ["onboarding_completed"]),
    ])
    return make_pipeline(FunctionTransformer(features), preprocess, model)


def profit(y_true, y_pred) -> float:
    """Expected profit of calling the customers predicted to churn (y_pred == 1).

    Used as a scorer in Lesson 2.7. It lives in this module, not in the lesson script,
    because a saved model that uses it stores it by reference (see `add_features`)."""
    flagged = y_pred == 1
    return (flagged & (y_true == 1)).sum() * SAVE_RATE * CUSTOMER_VALUE - flagged.sum() * CALL_COST


def split(X: pd.DataFrame, y: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """The split used in every churn lesson: 25% test, stratified, fixed seed."""
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=42
    )
    return X_train, X_test, y_train, y_test
