"""Tests for the corrected assessment script. Run: pytest test_fixed_churn.py"""

from __future__ import annotations

import numpy as np

import fixed_churn


def test_features_exclude_identifier_leak_and_raw_date() -> None:
    X, y = fixed_churn.load_features()
    assert not set(fixed_churn.EXCLUDED) & set(X.columns)
    assert "tenure_months" in X.columns and len(X) == len(y) == 5000


def test_pipeline_handles_unseen_and_missing_values() -> None:
    X, y = fixed_churn.load_features()
    model = fixed_churn.build_pipeline().fit(X.iloc[:4000], y.iloc[:4000])
    new = X.iloc[4000:4003].copy()
    new.loc[new.index[0], "country"] = "PT"          # never seen in training
    new.loc[new.index[1], "satisfaction_score"] = np.nan
    proba = model.predict_proba(new)[:, 1]
    assert proba.shape == (3,) and np.all((proba > 0) & (proba < 1))


def test_profit() -> None:
    y_true = np.array([1, 0, 1, 0])
    y_pred = np.array([1, 1, 0, 0])
    assert fixed_churn.profit(y_true, y_pred) == 1 * 0.2 * 500 - 2 * 5
