# Lesson 2.1: The Machine Learning Workflow with Scikit-learn

| | |
|---|---|
| **Week** | 2 - Machine Learning Fundamentals |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Week 1 (NumPy, pandas); ebook Chapters 4 and 5 |
| **Theory** | Ebook Chapter 5, sections 5.2, 5.6 and 5.10 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch05-machine-learning-fundamentals.md#52-the-ingredients-of-a-learning-system)) |
| **Code** | [`../code/lesson_01_workflow.py`](../code/lesson_01_workflow.py) |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Load a real dataset, separate features from the target and split it into training and test sets.
2. Use scikit-learn's estimator API: `fit`, `predict`, `transform` and `score`.
3. Build a baseline and judge a model against it with MAE, RMSE and R squared.
4. Combine preprocessing and a model in a pipeline.
5. Save a trained model and use it to predict for new data.

## Concept Recap

A supervised learning system has five ingredients: data (features `X` and target `y`), a model with parameters, a loss, an optimizer and an evaluation on data the model has not seen (Chapter 5). **scikit-learn** packages the model, loss and optimizer behind a uniform interface, the **estimator API**: every model has `fit(X, y)` to learn and `predict(X)` to infer; every preprocessing step has `fit` to learn its parameters and `transform` to apply them. Because the interface is uniform, swapping a linear model for a gradient boosting model is a one-line change, and steps can be chained in a **pipeline**. Evaluation always compares with a **baseline**: a model is only useful if it beats the simplest reasonable prediction.

| Term | Definition |
|---|---|
| **Estimator** | Any scikit-learn object that learns from data with `fit` |
| **Predictor** | An estimator with `predict` (a model) |
| **Transformer** | An estimator with `transform` (a preprocessing step) |
| **Hold-out test set** | Data set aside before any modeling, used for the final evaluation |
| **MAE / RMSE / R squared** | Average absolute error / square root of mean squared error / improvement over predicting the mean |

## Setup

Copy the week's [code](../code/README.md) folder into `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-02/lesson-code` and run `uv sync` there. The California housing dataset is downloaded by scikit-learn on first use (about 400 kB) and cached in `~/scikit_learn_data`.

## Step 1: Load the Data

```python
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
```

**Expected output**

```text
(20640, 9)
   MedInc  HouseAge  AveRooms  AveBedrms  Population  AveOccup  Latitude  Longitude  MedHouseVal
0  8.3252      41.0  6.984127   1.023810       322.0  2.555556     37.88    -122.23        4.526
1  8.3014      21.0  6.238137   0.971880      2401.0  2.109842     37.86    -122.22        3.585
2  7.2574      52.0  8.288136   1.073446       496.0  2.802260     37.85    -122.24        3.521
{'count': 20640.0, 'mean': 2.07, 'std': 1.15, 'min': 0.15, '25%': 1.2, '50%': 1.8, '75%': 2.65, 'max': 5.0}
```

**How it works**

- The California housing dataset comes from the 1990 U.S. census: each row is a district (a block group), with its median income, average house age, average numbers of rooms and bedrooms per household, population, average occupancy and location.
- The target, `MedHouseVal`, is the median house value in units of 100,000 dollars. The maximum of exactly 5.0 is suspicious: values above 500,000 dollars were **capped** in the original data. Real datasets often hide such limits; Lesson 2.2 looks at their effect.
- `as_frame=True` returns pandas objects, so you keep column names, which makes everything after this step easier to read.

## Step 2: Separate Features and Target, Then Split

```python
from sklearn.model_selection import train_test_split

X = df.drop(columns="MedHouseVal")
y = df["MedHouseVal"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print("train:", X_train.shape, "test:", X_test.shape)
print("mean target, train vs test:", round(y_train.mean(), 3), round(y_test.mean(), 3))
```

**Expected output**

```text
train: (16512, 8) test: (4128, 8)
mean target, train vs test: 2.072 2.055
```

**How it works**

- `X` is the feature matrix (one row per district), `y` the target vector. This naming convention is used everywhere in machine learning code.
- `train_test_split` shuffles the rows and sets aside 20% as the **test set** before anything else happens. From now on, every decision is made with the training data only; the test set is used at the very end of the lesson.
- `random_state=42` fixes the shuffle so the split is reproducible (Week 1, Lesson 1.5). Any number works; what matters is that it is fixed.
- The similar target means in both parts are a quick sanity check that the split is not accidentally unbalanced.

## Step 3: A Baseline

```python
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error


def report(name: str, y_true: pd.Series, y_pred: np.ndarray) -> None:
    mae = mean_absolute_error(y_true, y_pred)
    rmse = root_mean_squared_error(y_true, y_pred)
    r2 = r2_score(y_true, y_pred)
    print(f"{name:<22} MAE={mae:.3f}  RMSE={rmse:.3f}  R2={r2:.3f}")


baseline = DummyRegressor(strategy="mean").fit(X_train, y_train)
report("baseline (mean)", y_train, baseline.predict(X_train))
```

**Expected output**

```text
baseline (mean)        MAE=0.914  RMSE=1.156  R2=0.000
```

**How it works**

- `DummyRegressor` ignores the features and always predicts the training mean. It is the reference any real model must beat.
- Its R squared on the training data is exactly 0 by definition: R squared measures improvement over predicting the mean.
- Its MAE says that guessing the average misses by about 0.9, or 90,000 dollars, on average. Keep this number in mind.
- `root_mean_squared_error` is the current way to compute RMSE. Older code uses `mean_squared_error(..., squared=False)`, an argument that has since been removed.

## Step 4: The Estimator API with a Linear Model

```python
from sklearn.linear_model import LinearRegression

linear = LinearRegression()
linear.fit(X_train, y_train)
report("linear regression", y_train, linear.predict(X_train))

coefficients = pd.Series(linear.coef_, index=X.columns).round(3)
print(coefficients.to_dict())
print("intercept:", round(linear.intercept_, 2))
```

**Expected output**

```text
linear regression      MAE=0.529  RMSE=0.720  R2=0.613
{'MedInc': 0.449, 'HouseAge': 0.01, 'AveRooms': -0.123, 'AveBedrms': 0.783, 'Population': -0.0, 'AveOccup': -0.004, 'Latitude': -0.42, 'Longitude': -0.434}
intercept: -37.02
```

**How it works**

- `fit` learns the coefficients by least squares (Chapter 6, section 6.1); the learned values are stored in attributes ending with an underscore (`coef_`, `intercept_`), a scikit-learn convention for "learned from data".
- The model explains about 60% of the variance of the target on the training data (R squared 0.613) and cuts the baseline's MAE by about 40% (from 0.914 to 0.529).
- The coefficient of `MedInc` is positive: richer districts have more expensive houses, other features held constant. The large negative coefficients of `Latitude` and `Longitude` say that prices fall toward the north and east, away from the coast, but a linear function of coordinates is a crude way to describe geography. Raw coefficients are not comparable with each other, because the features have different units.

## Step 5: A Pipeline

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

scaled_linear = make_pipeline(StandardScaler(), LinearRegression())
scaled_linear.fit(X_train, y_train)
same = np.allclose(scaled_linear.predict(X_train), linear.predict(X_train))
print("same predictions as unscaled linear regression:", same)

standardized = pd.Series(scaled_linear[-1].coef_, index=X.columns).round(3)
print(standardized.sort_values(key=abs, ascending=False).to_dict())
```

**Expected output**

```text
same predictions as unscaled linear regression: True
{'Latitude': -0.897, 'Longitude': -0.87, 'MedInc': 0.854, 'AveBedrms': 0.339, 'AveRooms': -0.294, 'HouseAge': 0.123, 'AveOccup': -0.041, 'Population': -0.002}
```

**How it works**

- `make_pipeline` chains a transformer and a model. `fit` on the pipeline fits the scaler on the training data, transforms it, then fits the model on the result. `predict` applies the same scaling, then the model.
- For plain least squares, scaling does not change the predictions, as the check confirms. It changes the **coefficients**: after standardization, each coefficient is the effect of a one-standard-deviation change of its feature, so they become comparable. Median income and location dominate.
- Scaling becomes essential for regularized models (Lesson 2.2) and distance-based models; the pipeline guarantees it is always learned from training data only (Chapter 7, section 7.6).
- `scaled_linear[-1]` gives the last step of the pipeline: pipelines can be indexed like lists.

## Step 6: A More Powerful Model, the Same Interface

```python
from sklearn.ensemble import HistGradientBoostingRegressor

boosting = HistGradientBoostingRegressor(random_state=42)
boosting.fit(X_train, y_train)
report("gradient boosting", y_train, boosting.predict(X_train))
```

**Expected output**

```text
gradient boosting      MAE=0.275  RMSE=0.401  R2=0.880
```

**How it works**

- Changing the model is one line, because every estimator has the same interface.
- Gradient boosting (Chapter 6, section 6.6) captures non-linear effects and interactions, such as the very different price levels of coastal and inland locations, that a linear function of latitude and longitude cannot.
- These are **training** scores. A model that fits its training data better is not necessarily better on new data: that is why the next step uses the test set, and why Lesson 2.7 introduces cross-validation for choosing between models.

## Step 7: Final Evaluation on the Test Set

```python
for name, model in [("baseline (mean)", baseline), ("linear regression", linear),
                    ("gradient boosting", boosting)]:
    report(name, y_test, model.predict(X_test))
```

**Expected output**

```text
baseline (mean)        MAE=0.906  RMSE=1.145  R2=-0.000
linear regression      MAE=0.533  RMSE=0.746  R2=0.576
gradient boosting      MAE=0.311  RMSE=0.465  R2=0.835
```

**How it works**

- Each model is evaluated on the 4,128 districts it never saw. Linear regression performs about as well as on the training data: it has low variance. Gradient boosting loses a little compared with its training score, a small amount of overfitting, but it remains by far the best: its MAE is about a third of the baseline's.
- The baseline's R squared on the test set is slightly below zero (printed `-0.000`): it predicts the *training* mean, which is not exactly the mean of the test set.
- In a real project, you would choose the model with cross-validation on the training data (Lesson 2.7) and use the test set exactly once, for the model you finally choose. Here, the three test scores are shown together to make the workflow visible.

## Step 8: Save and Reuse the Model

```python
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
```

**Expected output**

```text
predicted median value: 432,019 dollars
```

**How it works**

- `joblib` saves the fitted model, including everything it learned, to a file. Loading it gives an identical model that predicts without retraining. This is how a model moves from a training script to an application.
- The new example must have **the same columns** as the training data. Passing a DataFrame with named columns lets scikit-learn check the names; with a plain NumPy array, a column mix-up would go unnoticed.
- A saved model only works with compatible library versions. Record the versions (your `uv.lock` does), and never load model files from untrusted sources: loading a joblib or pickle file can execute arbitrary code.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Splitting after preprocessing | Optimistic scores (information from the test set leaks) | Split first; put preprocessing in a pipeline |
| No baseline | A model that "works" but is barely better than the mean | Always report a `DummyRegressor` or `DummyClassifier` |
| Judging a model on training scores | Overfit models look best | Compare on validation or test data |
| Evaluating many models on the test set and keeping the best | The test score becomes optimistic | Choose with cross-validation; test once |
| Comparing raw coefficients of unscaled features | Wrong conclusions about importance | Standardize first, or use permutation importance (Lesson 2.4) |
| `mean_squared_error(..., squared=False)` from old tutorials | Error in current scikit-learn | `root_mean_squared_error` |

## Best Practices

- Split off a test set first, before looking closely at the data.
- Keep features in DataFrames with column names until the model.
- Start with a baseline and a linear model before trying complex models.
- Report the same set of metrics for every model.
- Save models together with the versions used to train them.

## Real-World Use Cases

- **Pricing and valuation:** real-estate, insurance and used-car platforms start from exactly this kind of regression workflow.
- **Forecasting resolution or delivery times** in support and logistics tools (the Week 1 tickets data could be used the same way).
- **Feature pipelines for LLM systems:** the same `fit`/`transform` discipline applies to scalers and encoders used with embeddings (Week 6).

## Knowledge Check

1. **KC 2.1.1** Why is the test set separated before anything else, even before exploring the data in detail?
2. **KC 2.1.2** The `DummyRegressor` has an R squared of exactly 0 on the training data. Why?
3. **KC 2.1.3** Why did scaling not change the predictions of `LinearRegression`, and why do the coefficients change?
4. **KC 2.1.4** Gradient boosting scores better on the training data than on the test data, while linear regression scores about the same on both. What does that tell you about each model?
5. **KC 2.1.5** What two precautions apply when you save and load a model with joblib?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md)

## Further Reading

- [scikit-learn: Getting started](https://scikit-learn.org/stable/getting_started.html) - the estimator API in ten minutes.
- [scikit-learn: Model persistence](https://scikit-learn.org/stable/model_persistence.html) - joblib, security and version compatibility.

> **Verification note:** every code block was executed on 2026-12-01 with scikit-learn 1.9.1, pandas 3.1.2 and NumPy 2.5.5; the outputs shown are the real outputs.
