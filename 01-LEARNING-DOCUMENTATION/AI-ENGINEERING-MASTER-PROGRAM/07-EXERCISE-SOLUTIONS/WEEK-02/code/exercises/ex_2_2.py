"""Solutions to Exercises 2.2.1 and 2.2.2: regularization and residual analysis."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing
from sklearn.linear_model import LassoCV, LinearRegression, RidgeCV
from sklearn.metrics import root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from ex_2_1 import load_split


# Exercise 2.2.1 ---------------------------------------------------------------
def compare_regularization() -> pd.DataFrame:
    """Coefficients of linear, Ridge and Lasso models (alphas chosen by 5-fold CV)."""
    X_train, X_test, y_train, y_test = load_split()
    models = {
        "linear": LinearRegression(),
        "ridge": RidgeCV(alphas=np.logspace(-3, 3, 13), cv=5),
        "lasso": LassoCV(cv=5, random_state=0, max_iter=10_000),
    }
    table = {}
    for name, model in models.items():
        pipeline = make_pipeline(StandardScaler(), model).fit(X_train, y_train)
        table[name] = pd.Series(pipeline[-1].coef_, index=X_train.columns)
        table[name]["test RMSE"] = root_mean_squared_error(y_test, pipeline.predict(X_test))
        table[name]["alpha"] = getattr(pipeline[-1], "alpha_", 0.0)
    return pd.DataFrame(table)


# Exercise 2.2.2 ---------------------------------------------------------------
def residuals_by_prediction(n_bins: int = 5) -> pd.DataFrame:
    """Residuals (actual - predicted) of the Lesson 2.1 linear model, by bin of prediction."""
    X, y = fetch_california_housing(return_X_y=True, as_frame=True)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = make_pipeline(StandardScaler(), LinearRegression()).fit(X_train, y_train)
    predicted = pd.Series(model.predict(X_test), index=X_test.index)
    frame = pd.DataFrame({"predicted": predicted, "residual": y_test - predicted,
                          "capped": y_test >= 5.0})  # the cap of Lesson 2.2
    frame["bin"] = pd.qcut(frame["predicted"], n_bins, labels=False)
    return frame.groupby("bin").agg(
        predicted_min=("predicted", "min"), predicted_max=("predicted", "max"),
        mean_residual=("residual", "mean"), share_capped=("capped", "mean"))


if __name__ == "__main__":
    pd.set_option("display.width", 120)
    print(compare_regularization().round(2).to_string())
    print(residuals_by_prediction().round(3).to_string())
    X, y = fetch_california_housing(return_X_y=True, as_frame=True)
    print(f"maximum target {y.max():.5f}; districts at 5.0 or more: {(y >= 5.0).sum()}, "
          f"exactly at the maximum: {(y == y.max()).sum()}")
