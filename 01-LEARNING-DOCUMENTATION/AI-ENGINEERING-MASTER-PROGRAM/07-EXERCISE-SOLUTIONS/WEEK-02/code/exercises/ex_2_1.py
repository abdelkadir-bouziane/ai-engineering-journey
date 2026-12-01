"""Solutions to Exercises 2.1.1 and 2.1.2: the workflow on the diabetes dataset."""

from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.base import RegressorMixin
from sklearn.datasets import load_diabetes
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import cross_val_score, train_test_split


def load_split() -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """442 patients, 10 features (already centered and scaled), 80/20 split."""
    X, y = load_diabetes(return_X_y=True, as_frame=True)
    return train_test_split(X, y, test_size=0.2, random_state=0)


# Exercise 2.1.1 ---------------------------------------------------------------
def cv_rmse(model: RegressorMixin, X_train: pd.DataFrame, y_train: pd.Series) -> tuple[float, float]:
    """Mean and standard deviation of the 5-fold cross-validated RMSE, on training data only."""
    scores = -cross_val_score(model, X_train, y_train, cv=5, scoring="neg_root_mean_squared_error")
    return float(scores.mean()), float(scores.std())


def test_scores(model: RegressorMixin, X_train: pd.DataFrame, X_test: pd.DataFrame,
                y_train: pd.Series, y_test: pd.Series) -> dict[str, float]:
    """Fit on the training set, score once on the test set."""
    predictions = model.fit(X_train, y_train).predict(X_test)
    return {"MAE": mean_absolute_error(y_test, predictions),
            "RMSE": root_mean_squared_error(y_test, predictions),
            "R2": r2_score(y_test, predictions)}


# Exercise 2.1.2 ---------------------------------------------------------------
def train_and_save(path: Path) -> LinearRegression:
    X_train, _, y_train, _ = load_split()
    model = LinearRegression().fit(X_train, y_train)
    joblib.dump(model, path)
    return model


def load_and_predict(path: Path, X: pd.DataFrame) -> pd.Series:
    model = joblib.load(path)
    return pd.Series(model.predict(X), index=X.index, name="predicted_progression")


if __name__ == "__main__":
    X_train, X_test, y_train, y_test = load_split()
    print(f"train {X_train.shape}, test {X_test.shape}, target mean {y_train.mean():.1f}")
    for name, model in [("baseline (mean)", DummyRegressor()), ("linear regression", LinearRegression())]:
        mean, std = cv_rmse(model, X_train, y_train)
        print(f"{name:<18} CV RMSE = {mean:.1f} +/- {std:.1f}")
    scores = test_scores(LinearRegression(), X_train, X_test, y_train, y_test)
    print("linear regression on the test set:", {k: round(v, 3) for k, v in scores.items()})
