"""Runnable code of 07-evaluation-and-model-selection.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_07_evaluation.py
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate

from churn_data import BASE_NUMERIC, ENGINEERED, build_pipeline, load_customers, split

customers = load_customers()
y = customers["churned"]
raw = customers.drop(columns=["churned"])
raw_train, raw_test, y_train, y_test = split(raw, y)
FEATURES = BASE_NUMERIC + ENGINEERED
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)


def logistic():
    return build_pipeline(FEATURES, LogisticRegression(max_iter=2000))


def boosting(**settings):
    defaults = {"learning_rate": 0.05, "max_leaf_nodes": 15, "max_iter": 1000, "early_stopping": True,
                "validation_fraction": 0.15, "n_iter_no_change": 30, "random_state": 42}
    return build_pipeline(FEATURES, HistGradientBoostingClassifier(**(defaults | settings)))


scoring = {"roc_auc": "roc_auc", "average_precision": "average_precision", "log_loss": "neg_log_loss"}
for name, model in [("logistic regression", logistic()), ("gradient boosting", boosting())]:
    results = cross_validate(model, raw_train, y_train, cv=cv, scoring=scoring, return_train_score=True)
    print(name)
    for metric in scoring:
        sign = -1 if metric == "log_loss" else 1  # scikit-learn maximizes, so it returns -log loss
        train, valid = sign * results[f"train_{metric}"], sign * results[f"test_{metric}"]
        print(f"  {metric:<18} train {train.mean():.3f}   validation {valid.mean():.3f} +/- {valid.std():.3f}")

from sklearn.model_selection import KFold, cross_val_score

for name, splitter in [("KFold", KFold(n_splits=5, shuffle=True, random_state=0)),
                       ("StratifiedKFold", cv)]:
    rates = [y_train.iloc[valid].mean() for _, valid in splitter.split(raw_train, y_train)]
    print(f"{name:<16} churn rate per validation fold: {np.round(rates, 3)}")

for seed in range(5):
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    scores = cross_val_score(logistic(), raw_train, y_train, cv=folds, scoring="roc_auc")
    print(f"split seed {seed}: ROC AUC = {scores.mean():.3f} +/- {scores.std():.3f}   folds {np.round(scores, 3)}")

from scipy.stats import loguniform, randint
from sklearn.model_selection import RandomizedSearchCV

space = {
    "histgradientboostingclassifier__learning_rate": loguniform(0.01, 0.3),
    "histgradientboostingclassifier__max_leaf_nodes": randint(4, 64),
    "histgradientboostingclassifier__min_samples_leaf": randint(10, 200),
    "histgradientboostingclassifier__l2_regularization": loguniform(1e-3, 10),
}
search = RandomizedSearchCV(boosting(), space, n_iter=25, cv=cv, scoring="roc_auc",
                            random_state=0, n_jobs=-1)
search.fit(raw_train, y_train)

results = pd.DataFrame(search.cv_results_).sort_values("rank_test_score")
results.columns = [c.removeprefix("param_histgradientboostingclassifier__") for c in results.columns]
columns = ["learning_rate", "max_leaf_nodes", "min_samples_leaf", "l2_regularization",
           "mean_test_score", "std_test_score"]
print(results[columns].head(5).round(3).to_string(index=False))
print("...")
print(results[columns].tail(3).round(3).to_string(index=False))

tuned_boosting = search.best_estimator_
logistic_scores = cross_val_score(logistic(), raw_train, y_train, cv=cv, scoring="roc_auc")
boosting_scores = cross_val_score(tuned_boosting, raw_train, y_train, cv=cv, scoring="roc_auc")
difference = boosting_scores - logistic_scores
print("logistic regression ", np.round(logistic_scores, 3))
print("tuned boosting      ", np.round(boosting_scores, 3))
print("difference          ", np.round(difference, 3), f"  mean {difference.mean():+.3f}")

from sklearn.model_selection import learning_curve

for name, model in [("logistic regression", logistic()), ("tuned boosting", tuned_boosting)]:
    sizes, train_scores, valid_scores = learning_curve(
        model, raw_train, y_train, train_sizes=[0.1, 0.25, 0.5, 1.0], cv=cv,
        scoring="roc_auc", n_jobs=-1)
    print(name)
    for size, train, valid in zip(sizes, train_scores.mean(axis=1), valid_scores.mean(axis=1)):
        print(f"  {size:>5} customers   train {train:.3f}   validation {valid:.3f}   gap {train - valid:.3f}")

from sklearn.model_selection import validation_curve
from sklearn.tree import DecisionTreeClassifier

depths = [1, 2, 3, 4, 5, 6, 8, 10, 15]
train_scores, valid_scores = validation_curve(
    build_pipeline(FEATURES, DecisionTreeClassifier(random_state=0)), raw_train, y_train,
    param_name="decisiontreeclassifier__max_depth", param_range=depths, cv=cv,
    scoring="roc_auc", n_jobs=-1)
for depth, train, valid in zip(depths, train_scores.mean(axis=1), valid_scores.mean(axis=1)):
    print(f"max_depth {depth:>2}   train {train:.3f}   validation {valid:.3f}")

from sklearn.metrics import make_scorer
from sklearn.model_selection import TunedThresholdClassifierCV

from churn_data import profit

churn_model = TunedThresholdClassifierCV(tuned_boosting, scoring=make_scorer(profit), cv=cv,
                                         store_cv_results=True)
churn_model.fit(raw_train, y_train)
print(f"best threshold: {churn_model.best_threshold_:.3f}")
thresholds, profits = churn_model.cv_results_["thresholds"], churn_model.cv_results_["scores"]
for target in [0.5, 0.3, 0.2, 0.1, 0.05, 0.03]:
    i = np.abs(thresholds - target).argmin()
    print(f"  threshold {thresholds[i]:.3f}: profit {profits[i]:>5,.0f} EUR per validation fold")

from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import cross_val_predict

balanced = build_pipeline(FEATURES, LogisticRegression(max_iter=2000, class_weight="balanced"))
print(f"actual churn rate: {y_train.mean():.3f}")
for name, model in [("logistic regression", logistic()), ("logistic, balanced", balanced),
                    ("tuned boosting", tuned_boosting)]:
    proba = cross_val_predict(model, raw_train, y_train, cv=cv, method="predict_proba")[:, 1]
    observed, predicted = calibration_curve(y_train, proba, n_bins=5, strategy="quantile")
    print(f"{name:<20} mean predicted {proba.mean():.3f}   ROC AUC {roc_auc_score(y_train, proba):.3f}"
          f"   Brier {brier_score_loss(y_train, proba):.3f}")
    print(f"  predicted per bin {np.round(predicted, 2)}")
    print(f"  observed per bin  {np.round(observed, 2)}")

from pathlib import Path

import joblib
from sklearn.metrics import average_precision_score

proba = churn_model.predict_proba(raw_test)[:, 1]
flagged = churn_model.predict(raw_test)
print(f"test ROC AUC          {roc_auc_score(y_test, proba):.3f}")
print(f"test avg precision    {average_precision_score(y_test, proba):.3f}   (churn rate {y_test.mean():.3f})")
print(f"customers flagged     {flagged.sum()} of {len(y_test)}")
print(f"profit on test set    {profit(y_test, flagged):,.0f} EUR")

rng = np.random.default_rng(0)
labels = y_test.to_numpy()
bootstrap = []
for _ in range(1000):
    rows = rng.integers(0, len(labels), len(labels))  # resample the test customers with replacement
    bootstrap.append(roc_auc_score(labels[rows], proba[rows]))
low, high = np.percentile(bootstrap, [2.5, 97.5])
print(f"95% bootstrap interval for the test ROC AUC: {low:.3f} to {high:.3f}")

Path("models").mkdir(exist_ok=True)
joblib.dump(churn_model, "models/churn_model.joblib")
