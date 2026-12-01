"""Runnable code of 06-feature-engineering-pipelines.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_06_features_pipelines.py
"""

import pandas as pd

from churn_data import load_customers, split

pd.set_option("display.width", 120)
customers = load_customers()
y = customers["churned"]
raw = customers.drop(columns=["churned"])
raw_train, raw_test, y_train, y_test = split(raw, y)

availability = {
    "customer_id": "identifier: never a feature",
    "signup_date": "known: derive tenure from it",
    "retention_offer_sent": "set AFTER the customer clicks 'cancel': target leakage",
}
for column in raw.columns:
    print(f"{column:<24} {availability.get(column, 'known on the reference date')}")

from churn_data import add_features

engineered = add_features(raw_train)
new_columns = ["tenure_months", "logins_per_active_user", "active_share",
               "new_without_onboarding", "unhappy_heavy_support", "inactive_two_weeks"]
print(engineered[new_columns].describe().T[["mean", "50%", "max"]].round(2))

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

BASE_NUMERIC = ["seats", "monthly_fee", "active_users", "logins_30d", "features_used",
                "last_login_days_ago", "support_tickets_90d", "avg_first_response_min",
                "satisfaction_score", "payment_failures_12m", "tenure_months"]
ENGINEERED = ["logins_per_active_user", "active_share", "new_without_onboarding",
              "unhappy_heavy_support", "inactive_two_weeks"]
CATEGORICAL = ["plan", "billing_cycle", "country", "industry"]


def build_pipeline(numeric: list[str], model) -> object:
    preprocess = ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  StandardScaler()), numeric),
        ("categorical", make_pipeline(SimpleImputer(strategy="constant", fill_value="missing"),
                                      OneHotEncoder(handle_unknown="ignore", min_frequency=20)),
         CATEGORICAL),
        ("flags", "passthrough", ["onboarding_completed"]),
    ])
    return make_pipeline(FunctionTransformer(add_features), preprocess, model)


pipeline = build_pipeline(BASE_NUMERIC + ENGINEERED, LogisticRegression(max_iter=2000))
pipeline.fit(raw_train, y_train)
names = pipeline[1].get_feature_names_out()
print(len(names), "model inputs, for example:", list(names[:3]), "...", list(names[-3:]))

from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)


def boosting():
    return HistGradientBoostingClassifier(learning_rate=0.05, max_iter=1000, max_leaf_nodes=15,
                                          early_stopping=True, validation_fraction=0.15,
                                          n_iter_no_change=30, random_state=42)


for model_name, make_model in [("logistic regression", lambda: LogisticRegression(max_iter=2000)),
                               ("gradient boosting", boosting)]:
    for features_name, numeric in [("base features", BASE_NUMERIC),
                                   ("+ engineered", BASE_NUMERIC + ENGINEERED)]:
        scores = cross_val_score(build_pipeline(numeric, make_model()), raw_train, y_train,
                                 cv=cv, scoring="roc_auc")
        print(f"{model_name:<20} {features_name:<14} ROC AUC = {scores.mean():.3f} +/- {scores.std():.3f}")

leaky_pipeline = build_pipeline(BASE_NUMERIC + ENGINEERED + ["retention_offer_sent"],
                                LogisticRegression(max_iter=2000))
leaky_scores = cross_val_score(leaky_pipeline, raw_train, y_train, cv=cv, scoring="roc_auc")
print(f"with retention_offer_sent: ROC AUC = {leaky_scores.mean():.3f}")

leaky_pipeline.fit(raw_train, y_train)
coefficients = pd.Series(leaky_pipeline[-1].coef_[0], index=leaky_pipeline[1].get_feature_names_out())
print("largest coefficient:", coefficients.abs().idxmax(), round(coefficients.abs().max(), 2))

import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif

rng = np.random.default_rng(0)
noise = pd.DataFrame(rng.normal(size=(len(y_train), 2000)))  # 2,000 columns of pure noise

selected_on_everything = SelectKBest(f_classif, k=20).fit(noise, y_train).transform(noise)
wrong = cross_val_score(LogisticRegression(max_iter=2000), selected_on_everything, y_train,
                        cv=cv, scoring="roc_auc")
right = cross_val_score(make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=2000)),
                        noise, y_train, cv=cv, scoring="roc_auc")
print(f"select features, then cross-validate: ROC AUC = {wrong.mean():.3f}")
print(f"selection inside the pipeline:        ROC AUC = {right.mean():.3f}")

from pathlib import Path

import joblib

Path("models").mkdir(exist_ok=True)
joblib.dump(pipeline, "models/churn_pipeline.joblib")
production_model = joblib.load("models/churn_pipeline.joblib")

new_customers = raw_test.head(3).copy()
new_customers.loc[new_customers.index[0], "country"] = "PT"         # never seen in training
new_customers.loc[new_customers.index[1], "industry"] = None         # missing
new_customers.loc[new_customers.index[2], "satisfaction_score"] = None
risk = production_model.predict_proba(new_customers)[:, 1]
print(pd.DataFrame({"customer_id": new_customers["customer_id"], "churn_risk": risk.round(3)}).to_string(index=False))
