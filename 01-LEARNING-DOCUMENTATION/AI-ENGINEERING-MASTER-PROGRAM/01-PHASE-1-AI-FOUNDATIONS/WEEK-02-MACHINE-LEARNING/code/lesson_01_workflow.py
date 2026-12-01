"""Runnable code of 01-ml-workflow-with-scikit-learn.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_01_workflow.py
"""

import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing

pd.set_option("display.width", 110)
pd.set_option("display.max_columns", 12)

housing = fetch_california_housing(as_frame=True)
df = housing.frame
print(df.shape)
print(df.head(3))
print(df["MedHouseVal"].describe().round(2).to_dict())

from sklearn.model_selection import train_test_split

X = df.drop(columns="MedHouseVal")
y = df["MedHouseVal"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print("train:", X_train.shape, "test:", X_test.shape)
print("mean target, train vs test:", round(y_train.mean(), 3), round(y_test.mean(), 3))

from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error


def report(name: str, y_true: pd.Series, y_pred: np.ndarray) -> None:
    mae = mean_absolute_error(y_true, y_pred)
    rmse = root_mean_squared_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    print(f"{name:<22} MAE={mae:.3f}  RMSE={rmse:.3f}  R2={r2:.3f}")


baseline = DummyRegressor(strategy="mean").fit(X_train, y_train)
report("baseline (mean)", y_train, baseline.predict(X_train))

from sklearn.linear_model import LinearRegression

linear = LinearRegression()
linear.fit(X_train, y_train)
report("linear regression", y_train, linear.predict(X_train))

coefficients = pd.Series(linear.coef_, index=X.columns).round(3)
print(coefficients.to_dict())
print("intercept:", round(linear.intercept_, 2))

from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

scaled_linear = make_pipeline(StandardScaler(), LinearRegression())
scaled_linear.fit(X_train, y_train)
same = np.allclose(scaled_linear.predict(X_train), linear.predict(X_train))
print("same predictions as unscaled linear regression:", same)

standardized = pd.Series(scaled_linear[-1].coef_, index=X.columns).round(3)
print(standardized.sort_values(key=abs, ascending=False).to_dict())

from sklearn.ensemble import HistGradientBoostingRegressor

boosting = HistGradientBoostingRegressor(random_state=42)
boosting.fit(X_train, y_train)
report("gradient boosting", y_train, boosting.predict(X_train))

for name, model in [("baseline (mean)", baseline), ("linear regression", linear),
                    ("gradient boosting", boosting)]:
    report(name, y_test, model.predict(X_test))

from pathlib import Path

import joblib

Path("models").mkdir(exist_ok=True)
joblib.dump(boosting, "models/housing_boosting.joblib")

loaded = joblib.load("models/housing_boosting.joblib")
new_district = pd.DataFrame([{
    "MedInc": 8.0, "HouseAge": 20.0, "AveRooms": 6.0, "AveBedrms": 1.0,
    "Population": 1200.0, "AveOccup": 2.8, "Latitude": 37.4, "Longitude": -122.1,
}])
print(f"predicted median value: {loaded.predict(new_district)[0] * 100_000:,.0f} dollars")
