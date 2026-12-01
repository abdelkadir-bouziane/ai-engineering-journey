"""Runnable code of 02-regression-models.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_02_regression.py
"""

import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing
from sklearn.model_selection import KFold, cross_val_score, train_test_split

housing = fetch_california_housing(as_frame=True).frame
X = housing.drop(columns="MedHouseVal")
y = housing["MedHouseVal"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

cv = KFold(n_splits=5, shuffle=True, random_state=0)


def cv_rmse(model, X_data=X_train, y_data=y_train) -> np.ndarray:
    """RMSE of each of the 5 cross-validation folds (lower is better)."""
    return -cross_val_score(model, X_data, y_data, cv=cv, scoring="neg_root_mean_squared_error")


def show(name: str, scores: np.ndarray) -> None:
    print(f"{name:<32} mean={scores.mean():7.3f}  worst fold={scores.max():8.3f}")

from sklearn.linear_model import LinearRegression
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

linear = make_pipeline(StandardScaler(), LinearRegression())
show("linear", cv_rmse(linear))

predictions = cross_val_predict(linear, X_train, y_train, cv=cv)
residuals = y_train - predictions
bins = pd.cut(y_train, [0, 1, 2, 3, 4, 4.99, 5.01])
print(residuals.groupby(bins, observed=True).mean().round(2).to_dict())
print("districts at the 5.0 cap:", int((y >= 5.0).sum()), f"({(y >= 5.0).mean():.1%})")

from sklearn.preprocessing import PolynomialFeatures

for degree in [1, 2, 3]:
    model = make_pipeline(StandardScaler(), PolynomialFeatures(degree, include_bias=False),
                          StandardScaler(), LinearRegression())
    show(f"polynomial degree {degree}", cv_rmse(model))

print(X_train[["AveOccup", "Population", "AveRooms"]].describe().loc[["50%", "max"]])

from sklearn.compose import make_column_transformer
from sklearn.preprocessing import FunctionTransformer

skewed = ["AveRooms", "AveBedrms", "Population", "AveOccup"]
log_skewed = make_column_transformer(
    (FunctionTransformer(np.log1p, feature_names_out="one-to-one"), skewed),
    remainder="passthrough",
    verbose_feature_names_out=False,
)

for degree in [1, 2, 3]:
    model = make_pipeline(log_skewed, StandardScaler(), PolynomialFeatures(degree, include_bias=False),
                          StandardScaler(), LinearRegression())
    show(f"log features + degree {degree}", cv_rmse(model))

from sklearn.linear_model import Ridge

for alpha in [0.1, 10, 100, 1000, 10000]:
    model = make_pipeline(log_skewed, StandardScaler(), PolynomialFeatures(3, include_bias=False),
                          StandardScaler(), Ridge(alpha=alpha))
    show(f"log + degree 3 + Ridge(alpha={alpha})", cv_rmse(model))

from sklearn.linear_model import Lasso

for alpha in [0.001, 0.01, 0.05, 0.1]:
    model = make_pipeline(log_skewed, StandardScaler(), PolynomialFeatures(2, include_bias=False),
                          StandardScaler(), Lasso(alpha=alpha, max_iter=20_000))
    model.fit(X_train, y_train)
    kept = model[:-2].get_feature_names_out()[model[-1].coef_ != 0]
    detail = list(kept) if len(kept) <= 6 else ""
    print(f"alpha={alpha:<6} kept {len(kept):>2} of 44 features {detail}")

from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
from sklearn.metrics import root_mean_squared_error

tuned_ridge = make_pipeline(log_skewed, StandardScaler(), PolynomialFeatures(3, include_bias=False),
                            StandardScaler(), RidgeCV(alphas=np.logspace(-2, 4, 13), cv=cv))
tuned_ridge.fit(X_train, y_train)
print("alpha chosen by cross-validation:", round(tuned_ridge[-1].alpha_, 1))

candidates = {
    "linear (Lesson 2.1)": linear,
    "log + degree 3 + RidgeCV": tuned_ridge,
    "gradient boosting": HistGradientBoostingRegressor(random_state=42),
}
for name, model in candidates.items():
    model.fit(X_train, y_train)
    print(f"{name:<28} test RMSE = {root_mean_squared_error(y_test, model.predict(X_test)):.3f}")
