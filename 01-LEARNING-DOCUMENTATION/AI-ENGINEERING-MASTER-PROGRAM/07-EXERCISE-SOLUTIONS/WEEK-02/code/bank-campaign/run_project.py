"""The bank campaign mini-project, milestone by milestone. Run: uv run python run_project.py"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import loguniform, randint
from sklearn.dummy import DummyClassifier
from sklearn.metrics import average_precision_score, make_scorer, roc_auc_score
from sklearn.model_selection import (
    RandomizedSearchCV,
    StratifiedKFold,
    cross_val_score,
    cross_validate,
    train_test_split,
)

from bank_data import CLIENT_CATEGORICAL, CLIENT_NUMERIC, CONTEXT, DATA, LEAKY, download, load_bank
from modeling import (
    NUMERIC,
    boosting,
    lift_at_top_share,
    logistic,
    precision_at_top_share,
    within_period,
    within_period_auc,
)

pd.set_option("display.width", 120)
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
TOP_10_PERCENT = make_scorer(precision_at_top_share, response_method="predict_proba", share=0.1)


def m1_audit(raw: pd.DataFrame, bank: pd.DataFrame) -> None:
    print("== M1: audit")
    print(f"raw rows {len(raw)}, exact duplicates {raw.duplicated().sum()}, clean rows {len(bank)}")
    print(f"subscription rate {bank['subscribed'].mean():.3f}")
    unknown = {c: int((raw[c] == "unknown").sum()) for c in CLIENT_CATEGORICAL if (raw[c] == "unknown").any()}
    print("'unknown' values:", unknown)
    print(f"pdays = 999 (never contacted): {(raw['pdays'] == 999).mean():.1%}; "
          f"default = 'yes': {(raw['default'] == 'yes').sum()} clients")
    by_year = bank.groupby("year").agg(contacts=("subscribed", "size"), rate=("subscribed", "mean"))
    print(by_year.round(3).to_string())


def m2_leakage(train: pd.DataFrame, y_train: pd.Series) -> None:
    print("== M2: leakage check")
    for name, numeric in [("with duration", NUMERIC + LEAKY), ("without duration", NUMERIC)]:
        scores = cross_val_score(logistic(numeric), train, y_train, cv=CV, scoring="roc_auc")
        print(f"logistic regression {name:<17} ROC AUC = {scores.mean():.3f}")


def m3_compare(train: pd.DataFrame, y_train: pd.Series) -> None:
    print("== M3: baseline and models (5-fold CV on the training set)")
    scoring = {"roc_auc": "roc_auc", "avg_precision": "average_precision", "top_10%": TOP_10_PERCENT}
    for name, model in [("baseline", DummyClassifier(strategy="prior")),
                        ("logistic regression", logistic()), ("gradient boosting", boosting())]:
        results = cross_validate(model, train, y_train, cv=CV, scoring=scoring, n_jobs=-1)
        print(f"{name:<20}" + "".join(
            f"  {m} {results[f'test_{m}'].mean():.3f} +/- {results[f'test_{m}'].std():.3f}" for m in scoring))


def m4_tune(train: pd.DataFrame, y_train: pd.Series) -> RandomizedSearchCV:
    print("== M4: tuning gradient boosting")
    space = {
        "histgradientboostingclassifier__learning_rate": loguniform(0.01, 0.3),
        "histgradientboostingclassifier__max_leaf_nodes": randint(4, 64),
        "histgradientboostingclassifier__min_samples_leaf": randint(20, 500),
        "histgradientboostingclassifier__l2_regularization": loguniform(1e-3, 10),
    }
    search = RandomizedSearchCV(boosting(), space, n_iter=20, cv=CV, scoring="roc_auc",
                                random_state=0, n_jobs=-1).fit(train, y_train)
    best = {k.split("__")[1]: v if isinstance(v, int | np.integer) else round(float(v), 3)
            for k, v in search.best_params_.items()}
    print(f"best CV ROC AUC {search.best_score_:.3f} with {best}")
    tuned = cross_val_score(search.best_estimator_, train, y_train, cv=CV, scoring="roc_auc")
    plain = cross_val_score(logistic(), train, y_train, cv=CV, scoring="roc_auc")
    print("per fold, tuned boosting minus logistic regression:", np.round(tuned - plain, 3))
    return search


def m5_test(model, train, y_train, test, y_test) -> None:
    print("== M5: the final test, once")
    proba = model.fit(train, y_train).predict_proba(test)[:, 1]
    top = precision_at_top_share(y_test, proba, 0.1)
    print(f"test ROC AUC {roc_auc_score(y_test, proba):.3f}, average precision "
          f"{average_precision_score(y_test, proba):.3f}")
    print(f"top 10% of the test list ({round(0.1 * len(y_test))} clients): {top:.1%} subscribe, "
          f"against {y_test.mean():.1%} on average (lift {top / y_test.mean():.1f})")


def m6_reality_check(bank: pd.DataFrame, train, y_train, test, y_test, settings: dict) -> None:
    """Analysis of the chosen model: tuned boosting settings, three sets of columns."""
    print("== M6: reality check")
    timing_only = boosting(numeric=CONTEXT, categorical=["month"], **settings)
    client_only = boosting(numeric=CLIENT_NUMERIC, categorical=CLIENT_CATEGORICAL, **settings)
    for name, model in [("all features", boosting(**settings)), ("timing only", timing_only),
                        ("client only", client_only)]:
        proba = model.fit(train, y_train).predict_proba(test)[:, 1]
        within, periods = within_period_auc(y_test, proba, test["period"])
        lift, _ = within_period(y_test, proba, test["period"], lift_at_top_share)
        print(f"{name:<13} test ROC AUC {roc_auc_score(y_test, proba):.3f}   "
              f"within-month ROC AUC {within:.3f} ({periods} months)   "
              f"lift {lift_at_top_share(y_test, proba):.1f} overall, {lift:.1f} within months")

    cut = int(len(bank) * 0.8)
    past, future = bank.iloc[:cut], bank.iloc[cut:]
    print(f"time split: train {past['period'].iloc[0]} to {past['period'].iloc[-1]} "
          f"(rate {past['subscribed'].mean():.3f}), test {future['period'].iloc[0]} to "
          f"{future['period'].iloc[-1]} (rate {future['subscribed'].mean():.3f})")
    for name, model in [("logistic regression", logistic()), ("tuned boosting", boosting(**settings))]:
        proba = model.fit(past, past["subscribed"]).predict_proba(future)[:, 1]
        print(f"{name:<20} future ROC AUC {roc_auc_score(future['subscribed'], proba):.3f}, "
              f"mean predicted {proba.mean():.3f}, top 10% {precision_at_top_share(future['subscribed'], proba):.3f}")
    outside = {c: f"{(~future[c].between(past[c].min(), past[c].max())).mean():.0%}" for c in CONTEXT}
    print("share of future contacts outside the training range:", outside)


if __name__ == "__main__":
    download()
    raw = pd.read_csv(DATA, sep=";")
    bank = load_bank()
    m1_audit(raw, bank)
    y = bank["subscribed"]
    train, test, y_train, y_test = train_test_split(bank, y, test_size=0.2, stratify=y, random_state=42)
    m2_leakage(train, y_train)
    m3_compare(train, y_train)
    search = m4_tune(train, y_train)
    m5_test(search.best_estimator_, train, y_train, test, y_test)
    settings = {name.split("__")[1]: value for name, value in search.best_params_.items()}
    m6_reality_check(bank, train, y_train, test, y_test, settings)
