# Lesson 2.2: Regression: Linear Models and Regularization

| | |
|---|---|
| **Week** | 2 - Machine Learning Fundamentals |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Lesson 2.1 |
| **Theory** | Ebook Chapter 6, sections 6.1 and 6.2; Chapter 5, sections 5.7 to 5.9 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch06-classical-machine-learning-algorithms.md#61-linear-regression)) |
| **Code** | [`../code/lesson_02_regression.py`](../code/lesson_02_regression.py) |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Analyze the residuals of a regression model to find what it misses.
2. Add polynomial features, and recognize overfitting and instability with cross-validation.
3. Use feature transformations (logarithms) to make linear models robust to extreme values.
4. Apply Ridge and Lasso regularization, read their effect on coefficients, and choose the strength by cross-validation.
5. Compare a tuned linear model with a tree ensemble honestly.

## Concept Recap

Linear regression predicts a weighted sum of the features. It can describe curves and interactions only if you give it transformed features, such as squares and products (**polynomial features**), which increases capacity and the risk of overfitting (Chapter 5). **Regularization** adds a penalty on the size of the coefficients: **Ridge** (L2) shrinks all of them, **Lasso** (L1) sets some exactly to zero. The penalty strength, `alpha` in scikit-learn, is a hyperparameter chosen on data the model did not train on. A single validation split can be misleading; **cross-validation** averages several splits and also shows how much the score varies (Chapter 7, section 7.9; Lesson 2.7 covers it in depth).

| Term | Definition |
|---|---|
| **Residual** | True value minus prediction |
| **Polynomial features** | Powers and products of features, such as `MedInc^2` or `MedInc Latitude` |
| **Ridge / Lasso** | Linear regression with an L2 / L1 penalty on coefficients |
| **alpha** | Regularization strength in scikit-learn's Ridge and Lasso (larger means stronger) |
| **Validation curve** | Score as a function of one hyperparameter |

## Step 1: Data and a Cross-Validation Helper

```python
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
```

**How it works**

- The same train/test split as Lesson 2.1 (same `random_state`), so results are comparable.
- `cv_rmse` trains and evaluates a model 5 times, each time holding out a different fifth of the training data, and returns the 5 RMSEs. Scikit-learn's scoring functions follow the convention "higher is better", which is why errors appear as negative scores (`neg_root_mean_squared_error`) and the helper flips the sign back.
- `show` prints the mean and the **worst fold**. Looking only at the mean can hide a disaster in one fold, as you are about to see.

## Step 2: What Does the Linear Model Miss?

```python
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
```

**Expected output**

```text
linear                           mean=  0.720  worst fold=   0.752
{Interval(0.0, 1.0, closed='right'): -0.34, Interval(1.0, 2.0, closed='right'): -0.28, Interval(2.0, 3.0, closed='right'): 0.04, Interval(3.0, 4.0, closed='right'): 0.63, Interval(4.0, 4.99, closed='right'): 1.31, Interval(4.99, 5.01, closed='right'): 1.07}
districts at the 5.0 cap: 992 (4.8%)
```

**How it works**

- `cross_val_predict` returns, for every training row, the prediction made by the fold model that did *not* train on that row: honest predictions for the whole training set.
- Grouping residuals by true value reveals a **systematic** pattern: the model overestimates cheap districts (negative residuals) and strongly underestimates expensive ones (residuals above 1, that is, more than 100,000 dollars). A linear function of these features cannot bend enough.
- Almost 5% of districts sit exactly at the cap of 5.0. Their real value is *at least* 500,000 dollars, so the target is censored: no model can learn how far above the cap they are. Keep such data limits in mind when reading errors.

## Step 3: Polynomial Features, Carelessly

```python
from sklearn.preprocessing import PolynomialFeatures

for degree in [1, 2, 3]:
    model = make_pipeline(StandardScaler(), PolynomialFeatures(degree, include_bias=False),
                          StandardScaler(), LinearRegression())
    show(f"polynomial degree {degree}", cv_rmse(model))

print(X_train[["AveOccup", "Population", "AveRooms"]].describe().loc[["50%", "max"]])
```

**Expected output**

```text
polynomial degree 1              mean=  0.720  worst fold=   0.752
polynomial degree 2              mean=  1.416  worst fold=   2.759
polynomial degree 3              mean=181.308  worst fold= 835.372
        AveOccup  Population    AveRooms
50%     2.817240      1167.0    5.235874
max  1243.333333     35682.0  141.909091
```

**How it works**

- `PolynomialFeatures(degree)` adds all powers and products up to that degree: 44 features at degree 2 and 164 at degree 3 from the original 8. In principle, this lets a linear model fit curves and interactions.
- Instead of helping, polynomial features make things worse. Degree 2 roughly doubles the mean error and quadruples the worst fold; degree 3 is a **disaster**, with a mean RMSE above 180 and one fold above 800, for a target whose values lie between 0.15 and 5. The table explains why: a few districts have extreme values (an average occupancy over 500 people per household, a population of over 35,000, where the medians are 2.8 and about 1,200). Cubed and multiplied together, such values become enormous, and the unregularized model fits them with huge coefficients that produce absurd predictions elsewhere.
- A single lucky validation split could have hidden this problem completely. The worst fold is the first thing to look at.

## Step 4: Fix the Features First

```python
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
```

**Expected output**

```text
log features + degree 1          mean=  0.673  worst fold=   0.706
log features + degree 2          mean=  0.620  worst fold=   0.655
log features + degree 3          mean=  0.721  worst fold=   1.007
```

**How it works**

- `log1p` (the logarithm of 1 + x) compresses the long tails of the four skewed features (Week 1, Lesson 1.5): a value of 1,000 becomes about 6.9. Extreme districts stop dominating.
- The `ColumnTransformer` applies the logarithm to the listed columns and passes the others through unchanged; `feature_names_out` keeps column names available for later steps.
- With transformed features, degrees 1 and 2 become stable, and degree 2 gives a solid improvement over the plain linear model (0.620 against 0.720). Degree 3 is much better than before but still unstable in one fold: a job for regularization. The lesson is general: **for linear models, the quality of the features matters more than the sophistication of the model.**

## Step 5: Ridge Regularization and the Validation Curve

```python
from sklearn.linear_model import Ridge

for alpha in [0.1, 10, 100, 1000, 10000]:
    model = make_pipeline(log_skewed, StandardScaler(), PolynomialFeatures(3, include_bias=False),
                          StandardScaler(), Ridge(alpha=alpha))
    show(f"log + degree 3 + Ridge(alpha={alpha})", cv_rmse(model))
```

**Expected output**

```text
log + degree 3 + Ridge(alpha=0.1) mean=  0.718  worst fold=   1.006
log + degree 3 + Ridge(alpha=10) mean=  0.664  worst fold=   0.784
log + degree 3 + Ridge(alpha=100) mean=  0.655  worst fold=   0.823
log + degree 3 + Ridge(alpha=1000) mean=  0.653  worst fold=   0.684
log + degree 3 + Ridge(alpha=10000) mean=  0.760  worst fold=   0.783
```

**How it works**

- The penalty shrinks the 164 coefficients. With weak regularization, the model keeps some of the instability of Step 4. As `alpha` grows, the worst fold improves and the mean reaches its best value; with very strong regularization, the coefficients are squeezed so much that the model underfits and the error rises again.
- This table is a **validation curve** (Chapter 7, section 7.11): it locates the balance between variance (left) and bias (right) on your data.
- The polynomial features are scaled again after expansion, because Ridge penalizes all coefficients equally and the expanded features have very different scales (Chapter 6, section 6.2).

## Step 6: Lasso Selects Features

```python
from sklearn.linear_model import Lasso

for alpha in [0.001, 0.01, 0.05, 0.1]:
    model = make_pipeline(log_skewed, StandardScaler(), PolynomialFeatures(2, include_bias=False),
                          StandardScaler(), Lasso(alpha=alpha, max_iter=20_000))
    model.fit(X_train, y_train)
    kept = model[:-2].get_feature_names_out()[model[-1].coef_ != 0]
    detail = list(kept) if len(kept) <= 6 else ""
    print(f"alpha={alpha:<6} kept {len(kept):>2} of 44 features {detail}")
```

**Expected output**

```text
alpha=0.001  kept 42 of 44 features
alpha=0.01   kept 30 of 44 features
alpha=0.05   kept 10 of 44 features
alpha=0.1    kept  5 of 44 features ['AveOccup', 'MedInc', 'HouseAge', 'Latitude', 'Latitude^2']
```

**How it works**

- Lasso's L1 penalty sets coefficients **exactly** to zero. As `alpha` grows, fewer features survive; with the strongest setting, only a handful remain.
- `model[:-2].get_feature_names_out()` asks the preprocessing steps (everything except the last scaler and the model) for the names of the features they produce, so you can see which ones Lasso kept: median income and location terms dominate, as in Lesson 2.1.
- Feature selection by Lasso is useful for interpretation and for models that must stay small, but the selected set can change from sample to sample when features are correlated. Do not over-interpret the exact list.
- `max_iter=20_000` gives the solver enough iterations to converge; with too few, scikit-learn emits a `ConvergenceWarning`, which you should treat as a real problem, not as noise.

## Step 7: Let Cross-Validation Choose, Then Test Once

```python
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
```

**Expected output**

```text
alpha chosen by cross-validation: 316.2
linear (Lesson 2.1)          test RMSE = 0.746
log + degree 3 + RidgeCV     test RMSE = 0.602
gradient boosting            test RMSE = 0.465
```

**How it works**

- `RidgeCV` tries each `alpha` with the given cross-validation and refits on all the training data with the best one. Passing `cv=cv` matters: by default, `RidgeCV` uses an efficient leave-one-out criterion which, on this data, is dominated by the few extreme districts and picks a much heavier regularization.
- On the test set, the carefully engineered linear model clearly beats plain linear regression. Gradient boosting still wins: it handles non-linearity, interactions and extreme values by construction.
- When would you still choose the linear model? When you need to explain every coefficient, to deploy without any tree library, to extrapolate smoothly, or to run in microseconds on a tiny device. The engineering choice depends on these constraints, not only on the score.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Trusting one validation split | A model that collapses in production | Cross-validate and look at the worst fold |
| Polynomial features on raw, skewed data | Huge coefficients, absurd predictions | Transform or clip extreme features first, regularize |
| Regularizing unscaled features | Some features escape the penalty | Scale before Ridge or Lasso (after polynomial expansion too) |
| Ignoring `ConvergenceWarning` | Coefficients that are not the true optimum | Increase `max_iter`, scale features, or simplify |
| Using `RidgeCV` defaults without checking | An `alpha` chosen by a criterion sensitive to outliers | Pass an explicit `cv` and inspect the chosen value |
| Reading Lasso's selection as "the important features" | Different features selected on another sample | Treat it as one plausible sparse model, not the truth |

## Best Practices

- Look at residuals by segment before adding complexity: they tell you what is missing.
- Transform skewed features (logarithms) before linear modeling.
- Treat `alpha` as a hyperparameter: use a validation curve, then a cross-validated selection.
- Report the worst fold alongside the mean.
- Compare with a tree ensemble before concluding that a linear model is "good enough".

## Real-World Use Cases

- **Demand and price models** in retail and real estate often use regularized linear models for their stability and explainability, with carefully transformed features.
- **High-dimensional data** (thousands of features, such as text counts or genomics) is a natural fit for Ridge and Lasso.
- **Linear probes on embeddings**: in Week 6, a logistic or Ridge model trained on top of embeddings is a standard way to build a fast classifier from a language model's representations.

## Knowledge Check

1. **KC 2.2.1** The residuals are positive for expensive districts and negative for cheap ones. What does this pattern tell you about the model?
2. **KC 2.2.2** Why did degree-3 polynomial features explode on some folds, and how did the logarithm help?
3. **KC 2.2.3** In the Ridge validation curve, what happens on the left (small `alpha`) and on the right (large `alpha`)?
4. **KC 2.2.4** What property of the L1 penalty makes Lasso select features, and why should the selected list be interpreted with care?
5. **KC 2.2.5** Give two reasons to deploy the regularized linear model even though gradient boosting has a lower test RMSE.

Answers: [07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md)

## Further Reading

- [scikit-learn: Linear models](https://scikit-learn.org/stable/modules/linear_model.html) - Ridge, Lasso, Elastic Net and their cross-validated versions.
- [scikit-learn: Common pitfalls in the interpretation of coefficients](https://scikit-learn.org/stable/auto_examples/inspection/plot_linear_model_coefficient_interpretation.html) - an excellent worked example.

> **Verification note:** every code block was executed on 2026-12-01 with scikit-learn 1.9.1; the outputs shown are the real outputs.
