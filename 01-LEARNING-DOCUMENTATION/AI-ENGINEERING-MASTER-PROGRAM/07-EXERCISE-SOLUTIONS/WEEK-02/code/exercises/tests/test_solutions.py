"""Tests for the Week 2 exercise solutions. Run from this folder (about 2 minutes):

    uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" pytest
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score

import ex_2_1
import ex_2_2
import ex_2_3
import ex_2_4
import ex_2_5
import ex_2_6
import ex_2_7


# 2.1 -------------------------------------------------------------------------
def test_diabetes_workflow() -> None:
    X_train, X_test, y_train, y_test = ex_2_1.load_split()
    assert X_train.shape == (353, 10) and X_test.shape == (89, 10)
    baseline, _ = ex_2_1.cv_rmse(DummyRegressor(), X_train, y_train)
    linear, _ = ex_2_1.cv_rmse(LinearRegression(), X_train, y_train)
    assert linear < baseline - 20
    scores = ex_2_1.test_scores(LinearRegression(), X_train, X_test, y_train, y_test)
    assert 0.3 < scores["R2"] < 0.4


def test_saved_model_predicts_the_same(tmp_path: Path) -> None:
    path = tmp_path / "diabetes.joblib"
    model = ex_2_1.train_and_save(path)
    _, X_test, _, _ = ex_2_1.load_split()
    reloaded = ex_2_1.load_and_predict(path, X_test)
    assert np.array_equal(reloaded.to_numpy(), model.predict(X_test))
    assert reloaded.index.equals(X_test.index)


# 2.2 -------------------------------------------------------------------------
def test_regularization_stabilizes_correlated_coefficients() -> None:
    table = ex_2_2.compare_regularization()
    assert table.loc["s2", "lasso"] == 0.0
    assert abs(table.loc["s1", "ridge"]) < abs(table.loc["s1", "linear"]) / 2
    rmse = table.loc["test RMSE"]
    assert rmse.max() - rmse.min() < 1.0


def test_residuals_reveal_the_capped_target() -> None:
    bins = ex_2_2.residuals_by_prediction()
    assert len(bins) == 5
    assert bins["predicted_min"].iloc[0] < 0  # impossible negative prices
    assert bins["share_capped"].iloc[-1] > 0.1 > bins["share_capped"].iloc[0]


# 2.3 -------------------------------------------------------------------------
def test_metrics_of_the_chapter_example() -> None:
    metrics = ex_2_3.metrics_from_counts(TP=70, FP=80, FN=30, TN=820)
    assert metrics["accuracy"] == pytest.approx(0.89)
    assert metrics["precision"] == pytest.approx(70 / 150)
    assert metrics["recall"] == pytest.approx(0.7)
    assert metrics["f1"] == pytest.approx(0.56)


def test_metrics_match_scikit_learn() -> None:
    rng = np.random.default_rng(0)
    y_true, y_pred = rng.integers(0, 2, 500), rng.integers(0, 2, 500)
    counts = ex_2_3.confusion_counts(y_true, y_pred)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
    assert counts == {"TP": tp, "FP": fp, "FN": fn, "TN": tn}
    metrics = ex_2_3.metrics_from_counts(**counts)
    assert metrics["precision"] == pytest.approx(precision_score(y_true, y_pred))
    assert metrics["recall"] == pytest.approx(recall_score(y_true, y_pred))
    assert metrics["f1"] == pytest.approx(f1_score(y_true, y_pred))


def test_metrics_edge_cases() -> None:
    no_alerts = ex_2_3.metrics_from_counts(**ex_2_3.confusion_counts([1, 0, 0], [0, 0, 0]))
    assert no_alerts["precision"] == 0.0 and no_alerts["f1"] == 0.0
    assert no_alerts["accuracy"] == pytest.approx(2 / 3)
    with pytest.raises(ValueError):
        ex_2_3.confusion_counts([1, 0], [1, 0, 1])


def test_readable_tree() -> None:
    rules, per_leaf = ex_2_3.readable_tree()
    assert rules.startswith("|--- logins_30d <= 1.50")
    assert len(per_leaf) == 4 and per_leaf["customers"].sum() == 1250
    assert per_leaf["churn_rate"].iloc[:2].min() > 0.5 > per_leaf["churn_rate"].iloc[-1]


# 2.4 -------------------------------------------------------------------------
def test_correlated_twin_splits_importance() -> None:
    importance = ex_2_4.importance_with_copy()
    assert importance["logins_30d"] < 0.08  # 0.113 without the twin (Lesson 2.4)
    assert importance["logins_30d_copy"] > 0


def test_drop_column_importance() -> None:
    scores = ex_2_4.drop_column_scores({
        "all": [], "original": ["logins_30d"], "copy": ["logins_30d_copy"],
        "both": ["logins_30d", "logins_30d_copy"],
    })["mean"]
    assert scores["all"] - scores["original"] < 0.01
    assert scores["all"] - scores["copy"] < 0.01
    assert scores["all"] - scores["both"] > 0.02


def test_early_stopping_curve() -> None:
    curve = ex_2_4.early_stopping_curve()
    best = int(curve["validation_loss"].idxmin())
    assert len(curve) == 106  # the initial prediction + 105 iterations
    assert len(curve) - 1 - best == 30  # stopped n_iter_no_change iterations after the best
    assert curve["train_loss"].is_monotonic_decreasing


# 2.5 -------------------------------------------------------------------------
def test_kmeans_without_scaling() -> None:
    ari, spread, medians = ex_2_5.unscaled_experiment()
    assert ari < 0.2
    assert spread.index[0] == "monthly_fee"
    assert medians["customers"].max() > 4000
    assert medians["logins_per_active_user"].max() - medians["logins_per_active_user"].min() < 1


def test_tree_explains_clusters() -> None:
    accuracy, rules = ex_2_5.explain_clusters()
    assert accuracy > 0.8
    assert rules.startswith("|--- seats")


# 2.6 -------------------------------------------------------------------------
def test_usage_threshold_is_visible() -> None:
    table = ex_2_6.churn_by_usage([-0.01, 1.99, 40])
    assert table["churn_rate"].iloc[0] > 0.5
    assert table["churn_rate"].iloc[1] < 0.15


def test_low_usage_flag_helps_logistic_regression() -> None:
    scores = ex_2_6.compare_feature_sets()
    lesson = scores["lesson features"]
    assert (scores["+ low_usage (< 2)"] > lesson).all()
    assert scores["+ low_usage (< 2)"].mean() > lesson.mean() + 0.02
    assert abs(scores["+ two ratios"].mean() - lesson.mean()) < 0.002


def test_low_usage_feature_values() -> None:
    frame = pd.DataFrame({
        "signup_date": pd.to_datetime(["2026-01-01"] * 3), "logins_30d": [3, 4, 10],
        "active_users": [2, 2, 2], "seats": [5, 5, 5], "onboarding_completed": [True] * 3,
        "support_tickets_90d": [0, 0, 0], "satisfaction_score": [4, 4, 4],
        "last_login_days_ago": [1, 1, 1], "monthly_fee": [30.0] * 3,
    })
    assert ex_2_6.with_low_usage(frame)["low_usage"].tolist() == [1, 0, 0]
    assert ex_2_6.with_low_usage_at_most_2(frame)["low_usage"].tolist() == [1, 1, 0]
    assert "low_usage" not in frame.columns  # the input is not modified


def test_target_encoding() -> None:
    table = ex_2_6.compare_encodings()
    assert table.loc["target encoding", "model inputs"] < table.loc["one-hot", "model inputs"]
    assert abs(table.loc["target encoding", "mean"] - table.loc["one-hot", "mean"]) < 0.01


# 2.7 -------------------------------------------------------------------------
def test_precision_at_k() -> None:
    assert ex_2_7.precision_at_k([1, 0, 1, 0, 0], [0.9, 0.8, 0.7, 0.2, 0.1], 3) == pytest.approx(2 / 3)
    assert ex_2_7.precision_at_k([0, 1], [0.1, 0.9], 1) == 1.0
    assert ex_2_7.precision_at_top_share([1] * 5 + [0] * 45, np.linspace(1, 0, 50), 0.1) == 1.0
    with pytest.raises(ValueError):
        ex_2_7.precision_at_k([1, 0], [0.5, 0.4], 3)


def test_boosting_wins_at_the_top_of_the_ranking() -> None:
    scores = ex_2_7.compare_at_10_percent()
    assert (scores["tuned boosting"] > scores["logistic regression"]).all()


def test_tuning_c_does_not_help() -> None:
    search = ex_2_7.tune_logistic_c()
    results = pd.DataFrame(search.cv_results_)
    moderate = results[results["param_logisticregression__C"].astype(float) > 0.05]
    assert moderate["mean_test_score"].max() - moderate["mean_test_score"].min() < 0.001


def test_nested_cross_validation() -> None:
    best, nested = ex_2_7.nested_cv()
    assert len(nested) == 5
    assert nested.mean() < best
    assert abs(best - nested.mean()) < 0.03
