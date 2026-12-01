# Lesson 2.4: Ensembles: Random Forest and Gradient Boosting

| | |
|---|---|
| **Week** | 2 - Machine Learning Fundamentals |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Lesson 2.3 |
| **Theory** | Ebook Chapter 6, sections 6.5 and 6.6; Chapter 7, section 7.12 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch06-classical-machine-learning-algorithms.md#65-ensembles-and-random-forests)) |
| **Code** | [`../code/lesson_04_ensembles.py`](../code/lesson_04_ensembles.py) · helpers: `code/churn_data.py` |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Train random forests, read their out-of-bag score, and explain how the number of trees affects results.
2. Train histogram gradient boosting with early stopping, and use its native support for categorical features.
3. Compare several models fairly with the same cross-validation, reporting mean and spread.
4. Compute permutation importance and explain why impurity-based importance can mislead.

## Concept Recap

An **ensemble** combines many models. A **random forest** averages deep trees trained on bootstrap samples with random feature subsets, which mainly reduces variance. **Gradient boosting** adds small trees one after another, each correcting the current errors, scaled by a learning rate; with **early stopping** on validation data, it is usually the strongest model for tabular data (Chapter 6, sections 6.5 and 6.6). To know which features a model relies on, **permutation importance** shuffles one feature at a time and measures how much a validation score drops; it is more reliable than the impurity-based importance stored in tree models (Chapter 7, section 7.12).

| Term | Definition |
|---|---|
| **Out-of-bag (OOB) score** | Validation score computed on the examples each tree did not see |
| **`n_iter_`** | Number of boosting iterations actually used after early stopping |
| **Native categorical support** | The model splits on categories directly, without one-hot encoding |
| **Permutation importance** | Drop in score when one feature's values are shuffled |

## Step 1: The Same Data, the Same Split

```python
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from churn_data import CATEGORICAL, load_customers, prepare, split

customers = load_customers()
X = prepare(customers)
y = customers["churned"]
X_train, X_test, y_train, y_test = split(X, y)
print(X_train.shape, X_test.shape)
```

**Expected output**

```text
(3750, 14) (1250, 14)
```

**How it works**

- `churn_data.py` contains the `prepare` function of Lesson 2.3 and the same split (25% test, stratified, `random_state=42`). Importing it guarantees that every lesson compares models on exactly the same data, a discipline worth keeping in your own projects.

## Step 2: Random Forests and the Number of Trees

```python
from sklearn.ensemble import RandomForestClassifier

for n_trees in [10, 100, 300]:
    forest = RandomForestClassifier(n_estimators=n_trees, min_samples_leaf=5, oob_score=True,
                                    n_jobs=-1, random_state=42)
    forest.fit(X_train.fillna(-1), y_train)
    test_auc = roc_auc_score(y_test, forest.predict_proba(X_test.fillna(-1))[:, 1])
    print(f"{n_trees:3d} trees: OOB accuracy={forest.oob_score_:.3f}  test AUC={test_auc:.3f}")
```

**Expected output**

```text
 10 trees: OOB accuracy=0.866  test AUC=0.795
100 trees: OOB accuracy=0.881  test AUC=0.814
300 trees: OOB accuracy=0.879  test AUC=0.814
```

**How it works**

- Each tree is deep (it only stops when leaves have fewer than 5 examples) and trained on a bootstrap sample with a random subset of features at each split. Averaging many such trees cancels much of their individual variance.
- More trees help, with diminishing returns: the jump from 10 to 100 trees is larger than from 100 to 300. More trees never make a forest overfit more; they only cost time and memory.
- `oob_score=True` evaluates each example with the trees that did not see it during training, a free validation estimate. It reports accuracy by default, which, as you know, is not very informative on this imbalanced target; the test AUC is the number to compare.
- `fillna(-1)` replaces missing values with a value outside the normal range of every feature, a simple trick that lets trees isolate "missing" with one split. `n_jobs=-1` trains trees in parallel on all CPU cores.

## Step 3: Gradient Boosting with Early Stopping

```python
from sklearn.ensemble import HistGradientBoostingClassifier

default_boosting = HistGradientBoostingClassifier(random_state=42).fit(X_train, y_train)
print("default:        AUC =", round(roc_auc_score(y_test, default_boosting.predict_proba(X_test)[:, 1]), 3),
      "| iterations:", default_boosting.n_iter_)

careful_boosting = HistGradientBoostingClassifier(
    learning_rate=0.05,
    max_iter=1000,
    max_leaf_nodes=15,
    early_stopping=True,
    validation_fraction=0.15,
    n_iter_no_change=30,
    random_state=42,
).fit(X_train, y_train)
print("early stopping: AUC =", round(roc_auc_score(y_test, careful_boosting.predict_proba(X_test)[:, 1]), 3),
      "| iterations:", careful_boosting.n_iter_)
```

**Expected output**

```text
default:        AUC = 0.783 | iterations: 100
early stopping: AUC = 0.8 | iterations: 105
```

**How it works**

- `HistGradientBoostingClassifier` handles missing values natively: no imputation needed. During training, each split learns whether missing values should go left or right.
- With default settings on a dataset of this size (fewer than 10,000 rows), early stopping is off, and the model runs its full 100 iterations with a fairly high learning rate (0.1) and trees of up to 31 leaves.
- The second model uses a smaller learning rate, smaller trees, and early stopping: it sets aside 15% of the training data, monitors the validation loss, and stops when it has not improved for 30 iterations. `n_iter_` shows how many trees were actually kept. Smaller steps and automatic stopping usually generalize better, as here.

## Step 4: Native Categorical Features

```python
X_cat = prepare(customers).assign(
    **{column: customers[column].astype("category") for column in CATEGORICAL}
)
X_cat_train, X_cat_test, _, _ = split(X_cat, y)

categorical_boosting = HistGradientBoostingClassifier(
    learning_rate=0.05, max_iter=1000, max_leaf_nodes=15, early_stopping=True,
    validation_fraction=0.15, n_iter_no_change=30, categorical_features="from_dtype", random_state=42,
).fit(X_cat_train, y_train)
auc = roc_auc_score(y_test, categorical_boosting.predict_proba(X_cat_test)[:, 1])
print("with plan, billing cycle, country and industry as categories: AUC =", round(auc, 3))
print("categorical features detected:", list(X_cat.columns[categorical_boosting.is_categorical_]))
```

**Expected output**

```text
with plan, billing cycle, country and industry as categories: AUC = 0.806
categorical features detected: ['plan', 'billing_cycle', 'country', 'industry']
```

**How it works**

- Columns with the pandas `category` dtype are treated as categorical by `categorical_features="from_dtype"` (the default in current scikit-learn). The model then splits by grouping categories (for example `{FR, DE} | {other countries}`) instead of needing one-hot columns.
- Adding the four categorical columns barely changes the result (0.806 against 0.800, well within the noise of a single test set): in the generated data, country and industry have no effect on churn, and the information about plan and billing cycle was already present in the two 0/1 flags. On real data, native categorical support is often a simple, strong improvement, especially for categories with many values. Measuring, rather than assuming, is the point.

## Step 5: A Fair Comparison with Cross-Validation

```python
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
models = {
    "majority baseline": DummyClassifier(strategy="most_frequent"),
    "logistic regression": make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                         StandardScaler(), LogisticRegression(max_iter=1000)),
    "decision tree (depth 4)": make_pipeline(SimpleImputer(strategy="median"),
                                             DecisionTreeClassifier(max_depth=4, random_state=42)),
    "random forest (300)": make_pipeline(SimpleImputer(strategy="constant", fill_value=-1),
                                         RandomForestClassifier(n_estimators=300, min_samples_leaf=5,
                                                                n_jobs=-1, random_state=42)),
    "gradient boosting (early stop)": careful_boosting,
}
for name, model in models.items():
    scores = cross_val_score(model, X_train, y_train, cv=cv, scoring="roc_auc")
    print(f"{name:<31} ROC AUC = {scores.mean():.3f} +/- {scores.std():.3f}")
```

**Expected output**

```text
majority baseline               ROC AUC = 0.500 +/- 0.000
logistic regression             ROC AUC = 0.760 +/- 0.018
decision tree (depth 4)         ROC AUC = 0.696 +/- 0.029
random forest (300)             ROC AUC = 0.791 +/- 0.019
gradient boosting (early stop)  ROC AUC = 0.791 +/- 0.019
```

**How it works**

- Every model is trained and evaluated on the same 5 folds of the **training** data. The test set is not touched: model selection happens here.
- The baseline's AUC of 0.5 is the floor: it ranks everyone equally.
- `+/-` is the standard deviation across folds. When two models differ by less than that, the comparison is not conclusive; when the gap is several times larger, it is.
- `cross_val_score` clones each model before fitting, so `careful_boosting`, which is already fitted, is retrained from scratch in each fold.
- The ensembles beat the single tree clearly (about 0.79 against 0.70). They lead logistic regression by about 0.03, roughly one and a half times the spread across folds: probably a real advantage, but a modest one. In Lesson 2.6, feature engineering changes this picture again.

## Step 6: What Does the Model Rely On? Permutation Importance

```python
from sklearn.inspection import permutation_importance

result = permutation_importance(careful_boosting, X_test, y_test, scoring="roc_auc",
                                n_repeats=10, random_state=42, n_jobs=-1)
importance = pd.Series(result.importances_mean, index=X_test.columns).sort_values(ascending=False)
print(importance.head(8).round(3).to_string())
```

**Expected output**

```text
logins_30d              0.113
tenure_months           0.049
last_login_days_ago     0.024
is_monthly              0.018
payment_failures_12m    0.014
features_used           0.012
onboarding_completed    0.006
active_users            0.005
```

**How it works**

- For each feature, `permutation_importance` shuffles its values in the test set (breaking its link with the target), recomputes the ROC AUC, and repeats 10 times. The average drop is the importance.
- The top features match the drivers built into the data: activity (logins, days since the last login, active users), tenure, monthly billing, payment failures, features used and onboarding. A model that relied mostly on an unexpected feature would deserve an investigation for leakage.
- One planted driver is missing from the top: satisfaction, which matters only in the rare combination of many tickets and a low score, and is missing for most customers. Permutation importance measures the *average* effect of a feature, so rare but strong effects rank low.
- Importances are computed on the test set here for illustration. In practice, use a validation set, so that the test set remains untouched.

## Step 7: Why Impurity-Based Importance Can Mislead

```python
rng = np.random.default_rng(0)
X_noise_train = X_train.fillna(-1).assign(random_noise=rng.normal(size=len(X_train)))
X_noise_test = X_test.fillna(-1).assign(random_noise=rng.normal(size=len(X_test)))

forest = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, n_jobs=-1, random_state=42)
forest.fit(X_noise_train, y_train)

impurity = pd.Series(forest.feature_importances_, index=X_noise_train.columns)
permutation = pd.Series(
    permutation_importance(forest, X_noise_test, y_test, scoring="roc_auc", n_repeats=10,
                           random_state=42, n_jobs=-1).importances_mean,
    index=X_noise_test.columns,
)
comparison = pd.DataFrame({"impurity_rank": impurity.rank(ascending=False).astype(int),
                           "permutation": permutation.round(3)})
print(comparison.sort_values("impurity_rank").head(8).to_string())
print("random_noise:", comparison.loc["random_noise"].to_dict())
```

**Expected output**

```text
                        impurity_rank  permutation
logins_30d                          1        0.075
tenure_months                       2        0.062
last_login_days_ago                 3        0.030
random_noise                        4       -0.002
features_used                       5        0.011
avg_first_response_min              6       -0.001
monthly_fee                         7        0.003
active_users                        8        0.008
random_noise: {'impurity_rank': 4.0, 'permutation': -0.002}
```

**How it works**

- `random_noise` is pure random numbers: by construction, it carries no information about churn.
- The forest's built-in `feature_importances_` (mean decrease in impurity, computed on training data) still gives it a respectable rank: a continuous feature with thousands of distinct values offers many split points, and deep trees use them to fit noise in the training data.
- Its permutation importance on test data is close to zero, the honest answer: shuffling it does not hurt predictions on new data.
- Rule: use impurity importance only as a rough, fast first look; use permutation importance on held-out data (or SHAP values) for any conclusion.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Comparing models on the test set | The "winner" is partly chosen by chance | Compare with cross-validation on training data |
| Reporting means without spread | Overconfident conclusions from tiny differences | Report mean +/- standard deviation |
| Boosting without early stopping, many deep trees | Overfitting, wasted training time | Smaller learning rate, smaller trees, `early_stopping=True` |
| Trusting `feature_importances_` | Noise or high-cardinality features look important | Permutation importance on held-out data |
| One-hot encoding many categories for boosting | Slower, often worse | Native categorical support (`category` dtype) |
| Interpreting importance as causation | Wrong business decisions | Importance describes the model, not the world (Chapter 7, section 7.12) |

## Best Practices

- Start ensembles with conservative settings (learning rate 0.05 to 0.1, small trees, early stopping), then tune (Lesson 2.7).
- Keep a fixed cross-validation object and reuse it for every comparison.
- Check that the most important features make sense to a domain expert.
- Prefer the simpler model when the difference is within the spread.

## Real-World Use Cases

- **Credit risk, fraud, churn and demand forecasting** in industry are dominated by gradient boosting (XGBoost, LightGBM, CatBoost, scikit-learn's histogram boosting).
- **Learning-to-rank:** search engines and recommendation systems often rank with boosted trees.
- **LLM systems:** a boosted model on cheap features can decide whether a request needs an expensive large model or a cheap small one (model routing, Week 16).

## Knowledge Check

1. **KC 2.4.1** Why does adding more trees to a random forest not cause overfitting, while adding more boosting iterations can?
2. **KC 2.4.2** What does early stopping need, and what does `n_iter_` tell you?
3. **KC 2.4.3** In Step 5, how do you decide whether the difference between two models is meaningful?
4. **KC 2.4.4** Why did a column of random numbers get a respectable impurity-based importance?
5. **KC 2.4.5** Why should permutation importance be computed on held-out data rather than on the training data?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md)

## Further Reading

- [scikit-learn: Ensembles](https://scikit-learn.org/stable/modules/ensemble.html) - random forests, histogram gradient boosting, categorical support.
- [scikit-learn: Permutation importance](https://scikit-learn.org/stable/modules/permutation_importance.html) - including the problem of correlated features.

> **Verification note:** every code block was executed on 2026-12-01 with scikit-learn 1.9.1; the outputs shown are the real outputs.
