# Week 2 Exercise Solutions

> Try each exercise before reading its solution. After reading a solution, close this file and rewrite your answer from memory.

Every exercise has a tested solution in [code/exercises/](code/exercises/): one module per lesson (`ex_2_1.py` to `ex_2_7.py`) and 21 tests. The modules import `churn_data` from the week's code folder through `paths.py`. Run the tests with the week's environment (about one minute):

```bash
cd 07-EXERCISE-SOLUTIONS/WEEK-02/code/exercises
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" pytest
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" python ex_2_6.py
```

Each module also runs as a script and prints the results quoted below (scikit-learn 1.9.1, 2026-12-01). Exercise 2.2.2 needs the California housing data, downloaded once by Lesson 2.1.

---

## Lesson 2.1

### Exercise 2.1.1: The Workflow on a New Dataset

```python
X, y = load_diabetes(return_X_y=True, as_frame=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)

for name, model in [("baseline (mean)", DummyRegressor()), ("linear regression", LinearRegression())]:
    scores = -cross_val_score(model, X_train, y_train, cv=5, scoring="neg_root_mean_squared_error")
    print(f"{name:<18} CV RMSE = {scores.mean():.1f} +/- {scores.std():.1f}")

predictions = LinearRegression().fit(X_train, y_train).predict(X_test)
print(mean_absolute_error(y_test, predictions), root_mean_squared_error(y_test, predictions),
      r2_score(y_test, predictions))
```

```text
train (353, 10), test (89, 10), target mean 151.6
baseline (mean)    CV RMSE = 78.3 +/- 3.4
linear regression  CV RMSE = 53.7 +/- 1.9
linear regression on the test set: {'MAE': 46.174, 'RMSE': 58.517, 'R2': 0.332}
```

**Explanation.** The linear model cuts the baseline's error by about a third (78.3 to 53.7), so the ten measurements carry real information. An R squared of 0.33 means the model explains a third of the variance of disease progression: useful for ranking patients by risk, far from precise for one patient. Nothing in the setup is wrong; medical outcomes depend on much more than ten measurements. The test RMSE (58.5) is higher than the cross-validated one (53.7) because 89 patients is a tiny test set: a few unusual patients move the score a lot. The cross-validation spread (1.9 for five folds of about 70 patients) gives an idea of this noise.

**Common wrong answers.** Fitting the baseline or the model on all 442 rows before splitting; reporting the cross-validated RMSE as the "test score"; forgetting the minus sign and reporting a negative RMSE.

### Exercise 2.1.2: Save, Reload, Predict

```python
def train_and_save(path: Path) -> LinearRegression:
    X_train, _, y_train, _ = load_split()
    model = LinearRegression().fit(X_train, y_train)
    joblib.dump(model, path)
    return model


def load_and_predict(path: Path, X: pd.DataFrame) -> pd.Series:
    model = joblib.load(path)
    return pd.Series(model.predict(X), index=X.index, name="predicted_progression")
```

**Explanation.** The saved file contains the fitted coefficients and intercept, so the predictions are bit-for-bit identical (`np.array_equal`, not just `np.allclose`). Returning a Series with the input's index keeps the link between each prediction and its patient, which a bare NumPy array loses. The test `test_saved_model_predicts_the_same` uses pytest's `tmp_path` fixture so that it does not leave files behind.

---

## Lesson 2.2

### Exercise 2.2.1: Regularization on Correlated Features

```text
           linear  ridge  lasso
age         -1.72  -1.39  -0.95
sex        -11.59 -11.09 -10.74
bmi         27.51  27.23  27.74
bp          14.37  13.94  13.53
s1         -31.22  -9.17 -10.51
s2          15.27  -1.89  -0.00
s3           1.17  -8.53  -8.52
s4           8.18   5.47   3.66
s5          35.84  26.37  28.08
s6           2.12   2.57   1.84
test RMSE   58.52  58.56  58.61
alpha        0.00  10.00   0.42
```

**Explanation.** `s1` and `s2` have a correlation of 0.90. Without regularization, least squares gives them large coefficients of opposite signs (-31.2 and +15.3) that partly cancel each other: a combination that fits the training data, but is unstable and impossible to interpret. Ridge (alpha 10) shrinks both toward a more moderate split; Lasso (alpha 0.42) sets `s2` exactly to zero and lets `s1` carry the shared information. Their test RMSE is practically identical, because all three models make almost the same predictions: they differ in **how** they spread the weight among correlated features, not in **what** they predict. The lesson: on correlated features, regularize before you interpret coefficients. Regularization did not improve the score here because, with 10 features and 353 patients, the plain model was not overfitting much.

### Exercise 2.2.2: What the Residuals Say

```text
     predicted_min  predicted_max  mean_residual  share_capped
bin
0           -1.014          1.329          0.102         0.004
1            1.329          1.812         -0.134         0.005
2            1.813          2.192         -0.077         0.012
3            2.193          2.679          0.011         0.030
4            2.680         11.500          0.115         0.172
maximum target 5.00001; districts at 5.0 or more: 992, exactly at the maximum: 965
```

**Explanation.** One impossible prediction: a **negative** house value (-1.014, that is, minus 101,400 dollars) in the first bin. One prediction outside the data: **11.5** (1.15 million dollars) in the last bin, although no district in the data has a value above 5.00001. A straight-line model extrapolates without limits. The mean residuals also change sign from bin to bin, which means the relationship is not linear (the systematic pattern that Lesson 2.2 fixed partly with `log1p` features).

The data problem: 992 districts (4.8%, as in Lesson 2.2) are at 5.0 or more, 965 of them at **exactly** 5.00001. The original census data was **capped** at about 500,000 dollars, so the true values of these districts are unknown, only "at least 500,000". In the top bin, 17.2% of the test districts are capped. Any model trained on this target learns that values stop at 5, and errors on expensive districts are partly measurement artifacts. Options in a real project: report metrics with and without capped districts, remove them if the use case allows it, or treat them as censored data. Always look for such piles of identical values at the edges of a target's range.

---

## Lesson 2.3

### Exercise 2.3.1: Metrics by Hand

```python
def confusion_counts(y_true: ArrayLike, y_pred: ArrayLike) -> dict[str, int]:
    actual = np.asarray(y_true).astype(bool)
    predicted = np.asarray(y_pred).astype(bool)
    if actual.shape != predicted.shape:
        raise ValueError(f"shapes differ: {actual.shape} and {predicted.shape}")
    return {"TP": int(np.sum(actual & predicted)), "FP": int(np.sum(~actual & predicted)),
            "FN": int(np.sum(actual & ~predicted)), "TN": int(np.sum(~actual & ~predicted))}


def metrics_from_counts(TP: int, FP: int, FN: int, TN: int) -> dict[str, float]:
    def ratio(numerator: int, denominator: int) -> float:
        return numerator / denominator if denominator else 0.0

    precision, recall = ratio(TP, TP + FP), ratio(TP, TP + FN)
    return {"accuracy": ratio(TP + TN, TP + FP + FN + TN), "precision": precision,
            "recall": recall, "f1": ratio(2 * precision * recall, precision + recall)}
```

```text
{'accuracy': 0.89, 'precision': 0.4666666666666667, 'recall': 0.7, 'f1': 0.56}
```

**Explanation.** Every metric is a ratio of the four counts. The `ratio` helper handles the undefined cases explicitly: when the model predicts no positive at all, precision is 0 / 0, which scikit-learn reports as 0.0 with a warning (`zero_division="warn"`); returning 0.0 matches that convention. F1 uses precision and recall, not the counts, so it also needs the guard. The tests compare the functions with scikit-learn on 500 random labels, and check the empty-prediction and wrong-shape cases.

**Common wrong answers.** Using `y_true == y_pred` to count true positives (it also counts true negatives); forgetting the guard and crashing with `ZeroDivisionError` on a model that predicts no churn, which is exactly the majority baseline.

### Exercise 2.3.2: A Tree for the Retention Team

```text
|--- logins_30d <= 1.50
|   |--- monthly_fee <= 13.88
|   |   |--- class: 0
|   |--- monthly_fee >  13.88
|   |   |--- class: 1
|--- logins_30d >  1.50
|   |--- tenure_months <= 3.01
|   |   |--- class: 0
|   |--- tenure_months >  3.01
|   |   |--- class: 0

      customers  churn_rate
leaf
2             6       0.667
3            52       0.615
5            80       0.312
6          1112       0.096
```

**For the retention team:** "Accounts with at most one login in the last 30 days are the highest risk: about 6 in 10 of them leave. Among active accounts, those that signed up less than three months ago churn three times more often than older ones (31% against 10%)."

**Why does leaf 2 predict "no churn"?** The class shown is the majority **in the training data**: that leaf held only 19 training customers, 37% of whom churned, so the majority was "stays". In the test set, only 6 customers land there and 4 churn: with so few customers, both rates are very noisy. Two lessons: read the leaf's **probability** (0.37 is almost three times the base rate of 13.5%, so these customers are high risk) rather than its class, which uses a 0.5 threshold; and do not trust a leaf with a handful of customers. In practice, set `min_samples_leaf` to avoid such tiny leaves.

---

## Lesson 2.4

### Exercise 2.4.1: When Importance Lies

```python
def with_noisy_copy(X: pd.DataFrame, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return X.assign(logins_30d_copy=X["logins_30d"] + rng.normal(0, 0.5, len(X)))
```

Permutation importance on the test set (top 4), then drop-column importance (5-fold cross-validation on the training data):

```text
tenure_months          0.058
logins_30d             0.057
last_login_days_ago    0.023
is_monthly             0.021
logins_30d_copy rank: 6 importance: 0.012
                       mean    std
all features          0.793  0.019
without logins_30d    0.786  0.015
without the copy      0.791  0.019
without both          0.759  0.022
without active_users  0.785  0.020
```

**Explanation.** Without the twin, `logins_30d` had a permutation importance of 0.113 (Lesson 2.4). With the twin, it drops to 0.057 and the twin gets 0.012: when one column is shuffled, the model still finds most of the information in the other one, so **each** looks much less important than the information they carry together. Drop-column importance tells the same story from the other side: removing either twin costs almost nothing (0.793 to 0.786 or 0.791), because the other one remains, but removing **both** costs 0.034.

Practical consequences: never conclude "this feature does not matter" from a low importance without checking for correlated features; measure the importance of **groups** of correlated features (drop or permute them together); and remember that real datasets are full of near-duplicates (`logins_30d` and `active_users` have a correlation of 0.90 in this data).

### Exercise 2.4.2: Watch Early Stopping Work

![Training and validation log loss per boosting iteration](code/exercises/figures/early_stopping.png)

```text
105 iterations, 105 trees kept; best validation loss 0.3181 at iteration 75, 0.3201 at the end
training loss at iteration 75: 0.2435, at the end: 0.2249
```

**Explanation.** The training loss keeps falling: with more trees, the model fits its training data ever more closely. The validation loss falls quickly for about 30 iterations, then flattens; its minimum is at iteration 75. Training stops at 105 because `n_iter_no_change=30`: after 30 iterations without improvement of the validation loss, boosting gives up.

One detail surprises many people: **scikit-learn keeps all 105 trees**; it does not roll back to the best iteration (`len(model._predictors)` is 105). The extra 30 trees cost a little validation loss (0.3201 against 0.3181). This is why `n_iter_no_change` should not be too large, and why some libraries, such as LightGBM and XGBoost, offer an option to predict with the best iteration only.

---

## Lesson 2.5

### Exercise 2.5.1: K-Means Without Scaling

```text
ARI between unscaled and lesson clusters: 0.064
standard deviation of each raw column:
monthly_fee               1949.0
seats                       36.2
last_login_days_ago          9.6
logins_per_active_user       3.3
features_used                2.5
support_tickets_90d          1.3
         seats  monthly_fee  logins_per_active_user  features_used  last_login_days_ago  support_tickets_90d  customers
cluster
0          3.0         45.0                     5.0            5.0                  2.0                  1.0       4287
1         66.5       3519.0                     4.9            5.0                  2.0                  2.0        434
2        199.0      10560.0                     5.1            5.0                  2.0                  2.0         59
3        120.0       6298.5                     4.7            5.0                  2.0                  2.0        220
```

**Explanation.** K-Means minimizes Euclidean distances, so a column with a standard deviation of 1,949 (the monthly fee, in euros) outweighs a column with a standard deviation of 1.3 (tickets) by a factor of more than 1,000. The four clusters are simply **fee bands**: 4,287 ordinary customers and three groups of large accounts. Engagement, the most useful dimension for churn, is identical in all four clusters (medians of 4.7 to 5.1 logins per user). The ARI of 0.064 confirms that these clusters have almost nothing in common with the lesson's. Scaling is not a technical detail: it decides what "similar" means.

### Exercise 2.5.2: Explain the Clusters with a Tree

```text
depth-3 tree reproduces 83.3% of the cluster labels
|--- seats <= 7.50
|   |--- features_used <= 4.50
|   |   |--- logins_per_active_user <= 5.37
|   |   |   |--- class: 1
|   |   |--- logins_per_active_user >  5.37
|   |   |   |--- class: 0
|   |--- features_used >  4.50
|   |   |--- logins_per_active_user <= 4.45
|   |   |   |--- class: 1
|   |   |--- logins_per_active_user >  4.45
|   |   |   |--- class: 0
|--- seats >  7.50
... (clusters 2 and 3, split by logins_per_active_user at 4.32)
```

**Explanation.** The first split separates small accounts (up to 7 seats: clusters 0 and 1) from large ones (clusters 2 and 3), and the next splits separate engaged from disengaged customers, using logins per user and the number of features used. This matches the descriptions of Lesson 2.5: "small engaged", "small disengaged", "large, less engaged", "large engaged". Three levels of rules reproduce 83% of the labels: good enough to explain the segmentation to a business team ("a small account that uses at most four features and logs in at most about five times per user per month belongs to the disengaged segment"), while the K-Means model remains the reference for assigning customers.

---

## Lesson 2.6

### Exercise 2.6.1: Find a Feature in the Data

**Part A.**

| Column | Decision | Reason |
|---|---|---|
| `days_since_last_payment_failure` | Use | Computed from billing events before 1 July 2026 |
| `cancellation_reason` | Never | Exists only for customers who cancel: target leakage |
| `support_tickets_next_30d` | Never | Counts tickets of July 2026, after the prediction date: information from the future |
| `nps_score_q2` | Use, with care | Known in April 2026; expect missing values (not everybody answers), and use the missing indicator |
| `total_logins_lifetime` | Not as computed | The export of 1 December 2026 includes logins from July to November. Recompute it from logins before 1 July 2026, and it becomes usable |

The last one is the most dangerous kind of leakage: the column is legitimate, but computed at the wrong date. A customer who churned in August stops logging in, so the "lifetime" count of churners is lower than it was on 1 July.

**Part B.**

```text
               customers  churn_rate
usage
(-0.01, 0.99]         44       0.659
(0.99, 1.49]         141       0.582
(1.49, 1.99]          60       0.600
(1.99, 2.0]          227       0.207
(2.0, 2.49]           74       0.108
(2.49, 2.99]         140       0.121
(2.99, 3.5]          402       0.127
(3.5, 40.0]         2662       0.088
```

```python
def with_low_usage(df: pd.DataFrame) -> pd.DataFrame:
    features = add_features(df)
    return features.assign(low_usage=(features["logins_per_active_user"] < 2).astype(int))
```

```text
   lesson features  + two ratios  + low_usage (<= 2)  + low_usage (< 2)
0            0.765         0.765               0.787              0.797
1            0.809         0.810               0.823              0.830
2            0.775         0.775               0.792              0.803
3            0.801         0.801               0.808              0.819
4            0.807         0.806               0.829              0.838
                     mean    std  folds improved
lesson features     0.791  0.018               0
+ two ratios        0.791  0.018               2
+ low_usage (<= 2)  0.808  0.016               5
+ low_usage (< 2)   0.817  0.016               5
```

**Explanation.** The decile table shows a cliff: below 2 logins per active user, about 60% of customers churn; above, about 10%. The refined table shows that the value 2.0 exactly belongs to the low-risk side (21%), so the threshold is "strictly fewer than 2". Logistic regression cannot create such a cliff from a continuous column (it can only make risk rise or fall smoothly), so the flag gives it new information. The result: 0.791 to 0.817, better in all five folds, and even slightly above the **tuned boosting model** of Lesson 2.7 (0.808, without the flag). One feature found by looking at the data did more than 25 rounds of hyperparameter search.

The two ratios change nothing (differences of 0.001 or less, in both directions): most feature ideas do not help, which is why you measure each one.

One honest caveat: the threshold was chosen by looking at the same training data that cross-validation then uses, so the estimate is very slightly optimistic. The risk is small here (one number chosen from a very clear pattern), but with many thresholds tried, it would grow. The test set remains the final judge. (The data generator of this course does contain a rule "fewer than 2 logins per active user"; on real data, you will rarely find such a clean cliff, but the method is the same.)

### Exercise 2.6.2: Target Encoding

```text
                  mean    std  model inputs
one-hot          0.791  0.018          39.0
target encoding  0.793  0.015          23.0
categories per column: {'plan': 3, 'billing_cycle': 2, 'country': 8, 'industry': 6}
```

**Explanation.** Same performance, fewer inputs (each categorical column becomes one number instead of one column per category). With 2 to 8 categories per column, one-hot encoding is perfectly fine; target encoding becomes the better choice with **many** categories (thousands of products, cities or customer IDs), where one-hot encoding would create thousands of sparse columns. `TargetEncoder.fit_transform` uses **cross fitting**: the encoding of each training row is computed from the other folds, never from the row's own target, otherwise the encoded column would contain the answer (a form of target leakage, Chapter 7, section 7.2). At prediction time, `transform` uses the encoding learned on all training data.

---

## Lesson 2.7

### Exercise 2.7.1: Precision at k

```python
def precision_at_k(y_true: ArrayLike, scores: ArrayLike, k: int) -> float:
    labels, scores = np.asarray(y_true), np.asarray(scores)
    if not 1 <= k <= len(scores):
        raise ValueError(f"k must be between 1 and {len(scores)}, got {k}")
    top = np.argsort(-scores, kind="stable")[:k]
    return float(labels[top].mean())


def precision_at_top_share(y_true: ArrayLike, scores: ArrayLike, share: float = 0.1) -> float:
    return precision_at_k(y_true, scores, max(1, round(share * len(np.asarray(scores)))))


PRECISION_AT_10_PERCENT = make_scorer(precision_at_top_share, response_method="predict_proba",
                                      share=0.1)
```

```text
   logistic regression  tuned boosting
0                0.467           0.493
1                0.520           0.600
2                0.520           0.560
3                0.547           0.587
4                0.520           0.653
mean: {'logistic regression': 0.515, 'tuned boosting': 0.579} | difference per fold: [0.027, 0.08, 0.04, 0.04, 0.133]
```

**Explanation.** Among the 75 customers called per validation fold (10% of 750), logistic regression finds about 39 churners and tuned boosting about 43: about five more saving opportunities per 75 calls, and boosting is ahead in every fold. In relative terms, boosting's advantage at the top of the ranking (+12%) is larger than its ROC AUC advantage (+2%), because ROC AUC averages over the whole ranking, while the team only acts on the top. Choose the metric that matches how the model is used.

`kind="stable"` makes ties deterministic. The scorer receives probabilities because of `response_method="predict_proba"` (for a binary problem, the probability of the positive class).

### Exercise 2.7.2: Does Tuning C Help Logistic Regression?

```text
 param_logisticregression__C  mean_test_score  std_test_score
                      0.0013           0.7846          0.0109
                      0.0023           0.7869          0.0116
                      0.0027           0.7874          0.0119
                      0.0826           0.7916          0.0160
                      ...
                      1.0323           0.7914          0.0179
                      ...
                     65.8133           0.7918          0.0188
best C: 14.558 score: 0.7918
```

**Explanation.** The prediction from Lesson 2.7, Step 1 was: tuning will not help, because the model's training and validation scores are almost equal (0.805 and 0.791), so it is not overfitting, and weaker regularization (larger `C`) has nothing to fix. The search confirms it: from `C = 0.08` to `C = 66`, the score varies by less than 0.001. Only very strong regularization (`C` below 0.003) hurts a little. The learning curve of Step 5 says the same thing: the model's limit is its capacity and its features, which is exactly what the `low_usage` flag of Exercise 2.6.1 fixed. When a model underfits, tune features, not regularization.

### Exercise 2.7.3: Nested Cross-Validation

```python
flat = boosting_search(n_iter=10).fit(raw_train, y_train)
outer = StratifiedKFold(n_splits=5, shuffle=True, random_state=1)
nested = cross_val_score(boosting_search(n_iter=10), raw_train, y_train, cv=outer, scoring="roc_auc")
```

```text
best score of a 10-trial search: 0.800
nested estimate of the procedure: 0.796 +/- 0.018  [0.796 0.8   0.763 0.803 0.818]
```

**Explanation.** `best_score_` is the maximum of 10 noisy estimates computed on the same folds, so it is biased upward: the winning configuration was chosen partly because it was lucky on those folds. In nested cross-validation, each outer fold is scored by a search that **never saw it**, so the estimate is honest: it measures the whole procedure "search 10 configurations, keep the best", which is what you would actually deploy. Here the optimism is small (0.800 against 0.796) because the search is small and the configurations are similar; with hundreds of trials or a small dataset, it can be much larger. The cost is the outer loop: five complete searches instead of one (about 250 fits instead of 50).
