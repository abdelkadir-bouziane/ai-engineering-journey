"""Solutions to Exercises 2.5.1 and 2.5.2: scaling in K-Means, explaining clusters."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text

import paths  # noqa: F401
from churn_data import load_customers

SKEWED = ["seats", "monthly_fee", "logins_per_active_user", "last_login_days_ago",
          "support_tickets_90d"]


def behavior_features() -> pd.DataFrame:
    """The six behavior columns of Lesson 2.5, Step 1."""
    customers = load_customers()
    return pd.DataFrame({
        "seats": customers["seats"],
        "monthly_fee": customers["monthly_fee"],
        "logins_per_active_user": customers["logins_30d"] / customers["active_users"].clip(lower=1),
        "features_used": customers["features_used"],
        "last_login_days_ago": customers["last_login_days_ago"],
        "support_tickets_90d": customers["support_tickets_90d"],
    })


def lesson_labels(behavior: pd.DataFrame) -> np.ndarray:
    """The k=4 clusters of Lesson 2.5: log1p on skewed columns, standardization, K-Means."""
    features = behavior.assign(**{c: np.log1p(behavior[c]) for c in SKEWED})
    X = StandardScaler().fit_transform(features)
    return KMeans(n_clusters=4, n_init=10, random_state=42).fit_predict(X)


# Exercise 2.5.1 ---------------------------------------------------------------
def unscaled_experiment() -> tuple[float, pd.Series, pd.DataFrame]:
    """K-Means on raw columns: agreement with the lesson's clusters, and what drives them."""
    behavior = behavior_features()
    raw_labels = KMeans(n_clusters=4, n_init=10, random_state=42).fit_predict(behavior)
    ari = adjusted_rand_score(lesson_labels(behavior), raw_labels)
    spread = behavior.std().sort_values(ascending=False)
    grouped = behavior.assign(cluster=raw_labels).groupby("cluster")
    medians = grouped.median().assign(customers=grouped.size())
    return ari, spread, medians


# Exercise 2.5.2 ---------------------------------------------------------------
def explain_clusters(max_depth: int = 3) -> tuple[float, str]:
    """A shallow tree that predicts the lesson's cluster from the raw columns."""
    behavior = behavior_features()
    labels = lesson_labels(behavior)
    tree = DecisionTreeClassifier(max_depth=max_depth, random_state=0).fit(behavior, labels)
    return tree.score(behavior, labels), export_text(tree, feature_names=list(behavior.columns))


if __name__ == "__main__":
    pd.set_option("display.width", 120)
    ari, spread, medians = unscaled_experiment()
    print(f"ARI between unscaled and lesson clusters: {ari:.3f}")
    print("standard deviation of each raw column:\n" + spread.round(1).to_string())
    print(medians.round(1).to_string())
    accuracy, rules = explain_clusters()
    print(f"depth-3 tree reproduces {accuracy:.1%} of the cluster labels")
    print(rules)
