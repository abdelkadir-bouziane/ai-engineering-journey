"""Runnable code of 03-classification-models.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_03_classification.py
"""

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier

pd.set_option("display.width", 110)

customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
print(customers.shape, "| churn rate:", round(customers["churned"].mean(), 3))

baseline = DummyClassifier(strategy="most_frequent").fit(customers, customers["churned"])
print("accuracy of always predicting 'no churn':",
      round(baseline.score(customers, customers["churned"]), 3))

from sklearn.model_selection import train_test_split

REFERENCE_DATE = pd.Timestamp("2026-07-01")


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


X = prepare(customers)
y = customers["churned"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)
print("churn rate train / test:", round(y_train.mean(), 3), round(y_test.mean(), 3))

from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

logistic = make_pipeline(
    SimpleImputer(strategy="median", add_indicator=True),
    StandardScaler(),
    LogisticRegression(C=1.0, max_iter=1000),
)
logistic.fit(X_train, y_train)

proba = logistic.predict_proba(X_test)[:, 1]
predicted = (proba >= 0.5).astype(int)
print("accuracy:", round((predicted == y_test).mean(), 3))
print("confusion matrix [[TN FP] [FN TP]]:\n", confusion_matrix(y_test, predicted))
print(classification_report(y_test, predicted, digits=3))
print("ROC AUC:", round(roc_auc_score(y_test, proba), 3))

from sklearn.metrics import precision_score, recall_score

CALL_COST = 5.0          # euros per retention call
CUSTOMER_VALUE = 500.0   # euros lost when a customer churns
SAVE_RATE = 0.2          # share of called churners who stay


def expected_profit(y_true: pd.Series, flagged: np.ndarray) -> float:
    saved = (flagged & (y_true == 1)).sum() * SAVE_RATE * CUSTOMER_VALUE
    return saved - flagged.sum() * CALL_COST


for threshold in [0.5, 0.3, 0.2, 0.1, 0.05]:
    flagged = proba >= threshold
    print(f"threshold {threshold:<4}  flagged={flagged.sum():4d}  "
          f"precision={precision_score(y_test, flagged):.2f}  recall={recall_score(y_test, flagged):.2f}  "
          f"profit={expected_profit(y_test, flagged):7.0f} EUR")

model = logistic[-1]
feature_names = logistic[:-1].get_feature_names_out(X.columns)
odds_ratios = pd.Series(np.exp(model.coef_[0]), index=feature_names).sort_values()
print("lowest odds ratios (protective):\n", odds_ratios.head(4).round(2).to_string())
print("highest odds ratios (risk):\n", odds_ratios.tail(4).round(2).to_string())

from sklearn.tree import DecisionTreeClassifier, export_text

for depth in [None, 4]:
    tree = make_pipeline(SimpleImputer(strategy="median"),
                         DecisionTreeClassifier(max_depth=depth, random_state=42))
    tree.fit(X_train, y_train)
    train_auc = roc_auc_score(y_train, tree.predict_proba(X_train)[:, 1])
    test_auc = roc_auc_score(y_test, tree.predict_proba(X_test)[:, 1])
    print(f"max_depth={depth!s:<5} depth reached={tree[-1].get_depth():2d}  "
          f"train AUC={train_auc:.3f}  test AUC={test_auc:.3f}")

small_tree = make_pipeline(SimpleImputer(strategy="median"),
                           DecisionTreeClassifier(max_depth=2, random_state=42)).fit(X_train, y_train)
print(export_text(small_tree[-1], feature_names=list(X.columns), decimals=1))

import time

from sklearn.svm import SVC

svm = make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                    StandardScaler(), SVC(kernel="rbf", C=1.0, gamma="scale"))
start = time.perf_counter()
svm.fit(X_train, y_train)
elapsed = time.perf_counter() - start  # the exact time depends on your machine
print("SVM trained in less than 2 seconds:", elapsed < 2)
print("SVM ROC AUC:", round(roc_auc_score(y_test, svm.decision_function(X_test)), 3))

depth4_tree = make_pipeline(SimpleImputer(strategy="median"),
                            DecisionTreeClassifier(max_depth=4, random_state=42)).fit(X_train, y_train)
scores = {
    "logistic regression": roc_auc_score(y_test, proba),
    "decision tree (depth 4)": roc_auc_score(y_test, depth4_tree.predict_proba(X_test)[:, 1]),
    "SVM (RBF)": roc_auc_score(y_test, svm.decision_function(X_test)),
}
for name, auc in sorted(scores.items(), key=lambda item: -item[1]):
    print(f"{name:<25} test ROC AUC = {auc:.3f}")
