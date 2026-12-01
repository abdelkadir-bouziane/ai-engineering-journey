"""Runnable code of 04-ensemble-methods.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_04_ensembles.py
"""

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from churn_data import CATEGORICAL, load_customers, prepare, split

customers = load_customers()
X = prepare(customers)
y = customers["churned"]
X_train, X_test, y_train, y_test = split(X, y)
print(X_train.shape, X_test.shape)

from sklearn.ensemble import RandomForestClassifier

for n_trees in [10, 100, 300]:
    forest = RandomForestClassifier(n_estimators=n_trees, min_samples_leaf=5, oob_score=True,
                                    n_jobs=-1, random_state=42)
    forest.fit(X_train.fillna(-1), y_train)
    test_auc = roc_auc_score(y_test, forest.predict_proba(X_test.fillna(-1))[:, 1])
    print(f"{n_trees:3d} trees: OOB accuracy={forest.oob_score_:.3f}  test AUC={test_auc:.3f}")

from sklearn.ensemble import HistGradientBoostingClassifier

default_boosting = HistGradientBoostingClassifier(random_state=42).fit(X_train, y_train)
print("default:        AUC =", round(roc_auc_score(y_test, default_boosting.predict_proba(X_test)[:, 1]), 3),
      "| iterations:", default_boosting.n_iter_)

careful_boosting = HistGradientBoostingClassifier(
    learning_rate=0.05,
    max_iter=1000,
    max_leaf_nodes=15,
    early_stopping=True,
    validation_fraction=0.15,
    n_iter_no_change=30,
    random_state=42,
).fit(X_train, y_train)
print("early stopping: AUC =", round(roc_auc_score(y_test, careful_boosting.predict_proba(X_test)[:, 1]), 3),
      "| iterations:", careful_boosting.n_iter_)

X_cat = prepare(customers).assign(
    **{column: customers[column].astype("category") for column in CATEGORICAL}
)
X_cat_train, X_cat_test, _, _ = split(X_cat, y)

categorical_boosting = HistGradientBoostingClassifier(
    learning_rate=0.05, max_iter=1000, max_leaf_nodes=15, early_stopping=True,
    validation_fraction=0.15, n_iter_no_change=30, categorical_features="from_dtype", random_state=42,
).fit(X_cat_train, y_train)
auc = roc_auc_score(y_test, categorical_boosting.predict_proba(X_cat_test)[:, 1])
print("with plan, billing cycle, country and industry as categories: AUC =", round(auc, 3))
print("categorical features detected:", list(X_cat.columns[categorical_boosting.is_categorical_]))

from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
models = {
    "majority baseline": DummyClassifier(strategy="most_frequent"),
    "logistic regression": make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                         StandardScaler(), LogisticRegression(max_iter=1000)),
    "decision tree (depth 4)": make_pipeline(SimpleImputer(strategy="median"),
                                             DecisionTreeClassifier(max_depth=4, random_state=42)),
    "random forest (300)": make_pipeline(SimpleImputer(strategy="constant", fill_value=-1),
                                         RandomForestClassifier(n_estimators=300, min_samples_leaf=5,
                                                                n_jobs=-1, random_state=42)),
    "gradient boosting (early stop)": careful_boosting,
}
for name, model in models.items():
    scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="roc_auc")
    print(f"{name:<31} ROC AUC = {scores.mean():.3f} +/- {scores.std():.3f}")

from sklearn.inspection import permutation_importance

result = permutation_importance(careful_boosting, X_test, y_test, scoring="roc_auc",
                                n_repeats=10, random_state=42, n_jobs=-1)
importance = pd.Series(result.importances_mean, index=X_test.columns).sort_values(ascending=False)
print(importance.head(8).round(3).to_string())

rng = np.random.default_rng(0)
X_noise_train = X_train.fillna(-1).assign(random_noise=rng.normal(size=len(X_train)))
X_noise_test = X_test.fillna(-1).assign(random_noise=rng.normal(size=len(X_test)))

forest = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, n_jobs=-1, random_state=42)
forest.fit(X_noise_train, y_train)

impurity = pd.Series(forest.feature_importances_, index=X_noise_train.columns)
permutation = pd.Series(
    permutation_importance(forest, X_noise_test, y_test, scoring="roc_auc", n_repeats=10,
                           random_state=42, n_jobs=-1).importances_mean,
    index=X_noise_test.columns,
)
comparison = pd.DataFrame({"impurity_rank": impurity.rank(ascending=False).astype(int),
                           "permutation": permutation.round(3)})
print(comparison.sort_values("impurity_rank").head(8).to_string())
print("random_noise:", comparison.loc["random_noise"].to_dict())
