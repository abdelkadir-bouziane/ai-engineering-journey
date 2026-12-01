# Lesson 2.7: Model Evaluation, Cross-Validation and Model Selection

| | |
|---|---|
| **Week** | 2 - Machine Learning Fundamentals |
| **Estimated time** | 75 minutes |
| **Prerequisites** | Lessons 2.3, 2.4 and 2.6 |
| **Theory** | Ebook Chapter 7, sections 7.8 to 7.13 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch07-features-evaluation-and-model-selection.md#78-metrics-for-classification)) |
| **Code** | [`../code/lesson_07_evaluation.py`](../code/lesson_07_evaluation.py) |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Evaluate a model with several metrics in one cross-validation run, on training and validation folds.
2. Explain why classification needs stratified folds, and how much a cross-validation estimate varies.
3. Tune hyperparameters with `RandomizedSearchCV` and read the results critically.
4. Compare two models fairly on the same folds.
5. Diagnose underfitting and overfitting with learning curves and validation curves.
6. Choose a decision threshold from business costs with `TunedThresholdClassifierCV`, and check that probabilities are calibrated.
7. Use the test set once, at the end, and report its uncertainty.

## Concept Recap

A model is chosen with **cross-validation on the training data**: every candidate (a model, a set of hyperparameters, a threshold) is trained on part of the folds and scored on the rest, and the mean and the **spread** of the scores guide the decision (Chapter 7, sections 7.9 and 7.10). Metrics must match the problem: on imbalanced data, ROC AUC measures ranking, **average precision** focuses on the rare class, and **log loss** and the **Brier score** measure the quality of probabilities (section 7.8). **Learning curves** and **validation curves** explain why a model disappoints (section 7.11). The **test set** is used once, for the final choice, and even its score has an uncertainty.

| Term | Definition |
|---|---|
| **`cross_validate`** | Cross-validation with several metrics, fit times and (optionally) training scores |
| **Stratified k-fold** | Folds that keep the class proportions of the whole dataset |
| **`RandomizedSearchCV`** | Tries random hyperparameter combinations, scored by cross-validation |
| **Paired comparison** | Comparing two models fold by fold, on the same folds |
| **`TunedThresholdClassifierCV`** | Chooses the decision threshold that maximizes a metric, by cross-validation |
| **Calibration** | Agreement between predicted probabilities and observed frequencies |
| **Brier score** | Mean squared difference between predicted probability and outcome (0 is perfect) |
| **Bootstrap interval** | Range of a metric over many resamples of the evaluation data |

## Step 1: Several Metrics in One Cross-Validation

```python
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate

from churn_data import BASE_NUMERIC, ENGINEERED, build_pipeline, load_customers, split

customers = load_customers()
y = customers["churned"]
raw = customers.drop(columns=["churned"])
raw_train, raw_test, y_train, y_test = split(raw, y)
FEATURES = BASE_NUMERIC + ENGINEERED
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)


def logistic():
    return build_pipeline(FEATURES, LogisticRegression(max_iter=2000))


def boosting(**settings):
    defaults = {"learning_rate": 0.05, "max_leaf_nodes": 15, "max_iter": 1000, "early_stopping": True,
                "validation_fraction": 0.15, "n_iter_no_change": 30, "random_state": 42}
    return build_pipeline(FEATURES, HistGradientBoostingClassifier(**(defaults | settings)))


scoring = {"roc_auc": "roc_auc", "average_precision": "average_precision", "log_loss": "neg_log_loss"}
for name, model in [("logistic regression", logistic()), ("gradient boosting", boosting())]:
    results = cross_validate(model, raw_train, y_train, cv=cv, scoring=scoring, return_train_score=True)
    print(name)
    for metric in scoring:
        sign = -1 if metric == "log_loss" else 1  # scikit-learn maximizes, so it returns -log loss
        train, valid = sign * results[f"train_{metric}"], sign * results[f"test_{metric}"]
        print(f"  {metric:<18} train {train.mean():.3f}   validation {valid.mean():.3f} +/- {valid.std():.3f}")
```

**Expected output**

```text
logistic regression
  roc_auc            train 0.805   validation 0.791 +/- 0.018
  average_precision  train 0.478   validation 0.454 +/- 0.028
  log_loss           train 0.314   validation 0.324 +/- 0.009
gradient boosting
  roc_auc            train 0.931   validation 0.797 +/- 0.023
  average_precision  train 0.765   validation 0.490 +/- 0.039
  log_loss           train 0.221   validation 0.313 +/- 0.014
```

**How it works**

- `cross_validate` is the multi-metric version of `cross_val_score`. With `return_train_score=True`, it also scores each model on the folds it was trained on, which shows overfitting directly. It also returns fit and score times (`results["fit_time"]`), useful when inference speed matters: boosting takes several times longer to train here.
- **Read the gaps.** Logistic regression scores almost the same on training and validation folds: it is not overfitting, and if it is limited, it is by its capacity or its features. Gradient boosting has a large gap (0.931 against 0.797 ROC AUC): it memorizes part of the training data, so more regularization might help. Step 3 tests that idea.
- **Read each metric against its baseline.** ROC AUC: 0.5 is random. Average precision: a random model scores the churn rate, about 0.135, so 0.45 to 0.49 is more than three times better than chance, but it also tells you that alerts will often be wrong. Log loss (lower is better): it measures the quality of the probabilities, and here boosting is slightly better too.
- scikit-learn always **maximizes** scores, so losses come with a minus sign (`neg_log_loss`). The code flips the sign back for display.

## Step 2: Stratified Folds and the Noise of an Estimate

```python
from sklearn.model_selection import KFold, cross_val_score

for name, splitter in [("KFold", KFold(n_splits=5, shuffle=True, random_state=0)),
                       ("StratifiedKFold", cv)]:
    rates = [y_train.iloc[valid].mean() for _, valid in splitter.split(raw_train, y_train)]
    print(f"{name:<16} churn rate per validation fold: {np.round(rates, 3)}")

for seed in range(5):
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    scores = cross_val_score(logistic(), raw_train, y_train, cv=folds, scoring="roc_auc")
    print(f"split seed {seed}: ROC AUC = {scores.mean():.3f} +/- {scores.std():.3f}   folds {np.round(scores, 3)}")
```

**Expected output**

```text
KFold            churn rate per validation fold: [0.125 0.115 0.144 0.153 0.136]
StratifiedKFold  churn rate per validation fold: [0.135 0.135 0.135 0.135 0.135]
split seed 0: ROC AUC = 0.791 +/- 0.018   folds [0.765 0.809 0.775 0.801 0.807]
split seed 1: ROC AUC = 0.790 +/- 0.024   folds [0.799 0.812 0.745 0.786 0.809]
split seed 2: ROC AUC = 0.788 +/- 0.024   folds [0.761 0.798 0.793 0.762 0.824]
split seed 3: ROC AUC = 0.790 +/- 0.030   folds [0.737 0.817 0.821 0.794 0.78 ]
split seed 4: ROC AUC = 0.790 +/- 0.029   folds [0.801 0.734 0.792 0.812 0.812]
```

**How it works**

- Plain `KFold` lets the churn rate of a fold drift from 11.5% to 15.3%. Each fold is then a slightly different problem, which adds noise to the comparison. `StratifiedKFold` keeps the rate identical in every fold. When you pass an integer (`cv=5`) to a scikit-learn function with a classifier, it uses stratified folds automatically; when you build the splitter yourself, choose it explicitly.
- **One validation fold is not a measurement.** With the same model and the same data, a single fold scores anywhere between 0.734 and 0.824, depending only on which customers it contains. The mean over 5 folds is much more stable (0.788 to 0.791), but not exact.
- The practical rule: a difference between two models that is smaller than about one standard deviation of the fold scores is not convincing on its own. Step 4 shows a better way to compare.
- Two other splitters matter in practice (Chapter 7, section 7.9): `GroupKFold` when several rows belong to the same entity (all invoices of one customer must be in the same fold), and `TimeSeriesSplit` when the model will predict the future. The mini-project uses a split by time.

## Step 3: Tune Hyperparameters with Random Search

```python
from scipy.stats import loguniform, randint
from sklearn.model_selection import RandomizedSearchCV

space = {
    "histgradientboostingclassifier__learning_rate": loguniform(0.01, 0.3),
    "histgradientboostingclassifier__max_leaf_nodes": randint(4, 64),
    "histgradientboostingclassifier__min_samples_leaf": randint(10, 200),
    "histgradientboostingclassifier__l2_regularization": loguniform(1e-3, 10),
}
search = RandomizedSearchCV(boosting(), space, n_iter=25, cv=cv, scoring="roc_auc",
                            random_state=0, n_jobs=-1)
search.fit(raw_train, y_train)

results = pd.DataFrame(search.cv_results_).sort_values("rank_test_score")
results.columns = [c.removeprefix("param_histgradientboostingclassifier__") for c in results.columns]
columns = ["learning_rate", "max_leaf_nodes", "min_samples_leaf", "l2_regularization",
           "mean_test_score", "std_test_score"]
print(results[columns].head(5).round(3).to_string(index=False))
print("...")
print(results[columns].tail(3).round(3).to_string(index=False))
```

**Expected output**

```text
 learning_rate  max_leaf_nodes  min_samples_leaf  l2_regularization  mean_test_score  std_test_score
         0.020               4               105              0.004            0.808           0.012
         0.020               7               110              0.003            0.802           0.015
         0.044               8                16              0.191            0.801           0.016
         0.098              50                92              0.465            0.800           0.018
         0.029              57               150              0.003            0.800           0.013
...
 learning_rate  max_leaf_nodes  min_samples_leaf  l2_regularization  mean_test_score  std_test_score
         0.265              62                49              3.691            0.789           0.018
         0.279              28               187              3.020            0.789           0.016
         0.277              38                52              0.002            0.782           0.018
```

**How it works**

- The parameter names follow the pipeline convention `step__parameter`; `make_pipeline` names each step after its class in lowercase.
- `loguniform(0.01, 0.3)` samples learning rates evenly on a **logarithmic** scale, so 0.01 to 0.03 is as likely as 0.1 to 0.3. Use it for every parameter whose effect is multiplicative (learning rates, regularization strengths). `randint(4, 64)` samples whole numbers from 4 to 63.
- Each of the 25 combinations is scored by 5-fold cross-validation on the training data only: 125 fits, run in parallel with `n_jobs=-1`. The test set is not touched. Afterwards, `search.best_estimator_` is the best combination refitted on all training data.
- The two best combinations share a pattern: **very small trees** (4 and 7 leaves), a **low learning rate** (0.02) and **large leaves** (more than 100 customers each), all forms of regularization. The best one scores 0.808, against 0.797 for the settings of Step 1. This supports the diagnosis of Step 1: the default model was overfitting. The three worst combinations all have high learning rates (above 0.26).
- Look at the spread before you celebrate. The best score is the maximum of 25 noisy estimates, so it is **optimistic**: part of its lead is luck (the "winner's curse", Chapter 7, section 7.10). The top five are separated by less than their own standard deviations; any of them is a reasonable choice.

## Step 4: Compare Models on the Same Folds

```python
tuned_boosting = search.best_estimator_
logistic_scores = cross_val_score(logistic(), raw_train, y_train, cv=cv, scoring="roc_auc")
boosting_scores = cross_val_score(tuned_boosting, raw_train, y_train, cv=cv, scoring="roc_auc")
difference = boosting_scores - logistic_scores
print("logistic regression ", np.round(logistic_scores, 3))
print("tuned boosting      ", np.round(boosting_scores, 3))
print("difference          ", np.round(difference, 3), f"  mean {difference.mean():+.3f}")
```

**Expected output**

```text
logistic regression  [0.765 0.809 0.775 0.801 0.807]
tuned boosting       [0.789 0.816 0.801 0.809 0.825]
difference           [0.024 0.007 0.025 0.008 0.018]   mean +0.016
```

**How it works**

- Both models are evaluated on **exactly the same five folds**. Some folds are harder than others for every model (the first fold is the hardest for both), so comparing fold by fold removes that shared noise: this is a **paired comparison**.
- The means differ by 0.016, less than the standard deviation of the fold scores (0.018 for logistic regression): by the rule of Step 2, inconclusive on its own. But tuned boosting wins **in every fold**. That consistency is much stronger evidence than the gap between two means.
- One caution remains: the boosting configuration was selected on these same training rows, so its score is still slightly optimistic. The fully rigorous procedure is **nested cross-validation** (the search runs inside each outer fold), at five times the cost. Here, the final test in Step 9 provides the independent check.
- Is a gain of this size worth it? Boosting is also less interpretable than logistic regression. The decision depends on the use case; in this lesson, the retention team values every churner found, and both models are easy to deploy as pipelines, so boosting goes forward.

## Step 5: Learning Curves - Would More Data Help?

```python
from sklearn.model_selection import learning_curve

for name, model in [("logistic regression", logistic()), ("tuned boosting", tuned_boosting)]:
    sizes, train_scores, valid_scores = learning_curve(
        model, raw_train, y_train, train_sizes=[0.1, 0.25, 0.5, 1.0], cv=cv,
        scoring="roc_auc", n_jobs=-1)
    print(name)
    for size, train, valid in zip(sizes, train_scores.mean(axis=1), valid_scores.mean(axis=1)):
        print(f"  {size:>5} customers   train {train:.3f}   validation {valid:.3f}   gap {train - valid:.3f}")
```

**Expected output**

```text
logistic regression
    300 customers   train 0.849   validation 0.711   gap 0.138
    750 customers   train 0.806   validation 0.766   gap 0.040
   1500 customers   train 0.794   validation 0.782   gap 0.012
   3000 customers   train 0.805   validation 0.791   gap 0.014
tuned boosting
    300 customers   train 0.776   validation 0.693   gap 0.083
    750 customers   train 0.857   validation 0.743   gap 0.113
   1500 customers   train 0.829   validation 0.782   gap 0.046
   3000 customers   train 0.854   validation 0.808   gap 0.046
```

**How it works**

- A learning curve retrains the model on growing subsets of each training fold and scores it on the same validation fold. The largest size, 3,000, is four-fifths of the 3,750 training customers.
- **Logistic regression** has almost converged: the gap between training and validation is small, and doubling the data from 1,500 to 3,000 customers adds less than 0.01. More data of the same kind will not help it much; better features or a more flexible model would (this is underfitting in the sense of Chapter 5: the model's capacity is the limit).
- **Boosting** keeps a larger gap and its validation score is still rising at the largest size. It would probably benefit from more customers: a flexible model needs more data to show its advantage.
- This is the most useful question a learning curve answers in a real project: should the team spend the next month collecting more data, or engineering features?

## Step 6: Validation Curves - Where Does Overfitting Start?

```python
from sklearn.model_selection import validation_curve
from sklearn.tree import DecisionTreeClassifier

depths = [1, 2, 3, 4, 5, 6, 8, 10, 15]
train_scores, valid_scores = validation_curve(
    build_pipeline(FEATURES, DecisionTreeClassifier(random_state=0)), raw_train, y_train,
    param_name="decisiontreeclassifier__max_depth", param_range=depths, cv=cv,
    scoring="roc_auc", n_jobs=-1)
for depth, train, valid in zip(depths, train_scores.mean(axis=1), valid_scores.mean(axis=1)):
    print(f"max_depth {depth:>2}   train {train:.3f}   validation {valid:.3f}")
```

**Expected output**

```text
max_depth  1   train 0.631   validation 0.631
max_depth  2   train 0.694   validation 0.693
max_depth  3   train 0.759   validation 0.747
max_depth  4   train 0.785   validation 0.744
max_depth  5   train 0.806   validation 0.731
max_depth  6   train 0.829   validation 0.728
max_depth  8   train 0.872   validation 0.679
max_depth 10   train 0.920   validation 0.636
max_depth 15   train 0.988   validation 0.620
```

**How it works**

- A validation curve varies **one** hyperparameter and records the training and validation scores for each value. With a single decision tree, the result is the textbook picture of Chapter 5.
- Shallow trees **underfit**: training and validation scores are equal and low. As depth grows, the training score climbs toward 1.0 while the validation score peaks and then falls: the deep trees **overfit**, learning the noise of individual customers.
- The best depth is where the validation score peaks (here 3 to 4), which is consistent with the depth-4 tree of Lesson 2.3. In practice you would choose it with a search, but the curve shows you the shape of the trade-off, which a single best value hides.

## Step 7: Choose the Threshold from Business Costs

The profit function of Lesson 2.3 now lives in `code/churn_data.py`, with the same assumptions (`CALL_COST = 5.0`, `CUSTOMER_VALUE = 500.0`, `SAVE_RATE = 0.2`):

```python skip
def profit(y_true, y_pred) -> float:
    flagged = y_pred == 1
    return (flagged & (y_true == 1)).sum() * SAVE_RATE * CUSTOMER_VALUE - flagged.sum() * CALL_COST
```

```python
from sklearn.metrics import make_scorer
from sklearn.model_selection import TunedThresholdClassifierCV

from churn_data import profit

churn_model = TunedThresholdClassifierCV(tuned_boosting, scoring=make_scorer(profit), cv=cv,
                                         store_cv_results=True)
churn_model.fit(raw_train, y_train)
print(f"best threshold: {churn_model.best_threshold_:.3f}")
thresholds, profits = churn_model.cv_results_["thresholds"], churn_model.cv_results_["scores"]
for target in [0.5, 0.3, 0.2, 0.1, 0.05, 0.03]:
    i = np.abs(thresholds - target).argmin()
    print(f"  threshold {thresholds[i]:.3f}: profit {profits[i]:>5,.0f} EUR per validation fold")
```

**Expected output**

```text
best threshold: 0.056
  threshold 0.502: profit 2,609 EUR per validation fold
  threshold 0.301: profit 4,269 EUR per validation fold
  threshold 0.196: profit 5,137 EUR per validation fold
  threshold 0.100: profit 6,418 EUR per validation fold
  threshold 0.047: profit 6,646 EUR per validation fold
  threshold 0.030: profit 6,557 EUR per validation fold
```

**How it works**

- `profit` is the function of Lesson 2.3, now used as a **scorer**: `make_scorer` turns any function of `(y_true, y_pred)` into something scikit-learn can maximize. The scorer becomes part of the model object, and Step 9 saves that object; as with `add_features` in Lesson 2.6, Step 7, a function that is saved with a model must live in an importable module, which is why `profit` is in `churn_data.py`.
- `TunedThresholdClassifierCV` fits the model on the training part of each fold, tries 100 thresholds on the validation part, and keeps the threshold with the best average profit. It then refits the model on all training data. The resulting object predicts with that threshold, so the threshold is saved and deployed with the model.
- This repeats the threshold table of Lesson 2.3, but honestly: Lesson 2.3 chose the threshold on the test set; here, the test set is not used.
- The tuned threshold is close to the value derived from the costs alone, `5 / (0.2 * 500) = 0.05` (Chapter 7, section 7.8). This agreement is not a coincidence: the cost rule assumes calibrated probabilities, and Step 8 checks that they are.
- Notice how **flat** the profit is around the best threshold: 0.03 and 0.1 earn almost as much. The precise value matters little; what matters is not using the default 0.5, which earns less than half as much.

## Step 8: Can You Trust the Probabilities?

```python
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import cross_val_predict

balanced = build_pipeline(FEATURES, LogisticRegression(max_iter=2000, class_weight="balanced"))
print(f"actual churn rate: {y_train.mean():.3f}")
for name, model in [("logistic regression", logistic()), ("logistic, balanced", balanced),
                    ("tuned boosting", tuned_boosting)]:
    proba = cross_val_predict(model, raw_train, y_train, cv=cv, method="predict_proba")[:, 1]
    observed, predicted = calibration_curve(y_train, proba, n_bins=5, strategy="quantile")
    print(f"{name:<20} mean predicted {proba.mean():.3f}   ROC AUC {roc_auc_score(y_train, proba):.3f}"
          f"   Brier {brier_score_loss(y_train, proba):.3f}")
    print(f"  predicted per bin {np.round(predicted, 2)}")
    print(f"  observed per bin  {np.round(observed, 2)}")
```

**Expected output**

```text
actual churn rate: 0.135
logistic regression  mean predicted 0.135   ROC AUC 0.791   Brier 0.095
  predicted per bin [0.02 0.05 0.08 0.15 0.38]
  observed per bin  [0.03 0.05 0.07 0.13 0.38]
logistic, balanced   mean predicted 0.400   ROC AUC 0.787   Brier 0.182
  predicted per bin [0.1  0.24 0.37 0.52 0.76]
  observed per bin  [0.03 0.06 0.07 0.13 0.38]
tuned boosting       mean predicted 0.133   ROC AUC 0.808   Brier 0.089
  predicted per bin [0.02 0.05 0.07 0.12 0.4 ]
  observed per bin  [0.03 0.04 0.06 0.12 0.41]
```

**How it works**

- `cross_val_predict` returns, for every training customer, the probability predicted by the model of the fold in which that customer was **not** used for training. These **out-of-fold** predictions behave like predictions on new data, so they can be checked without touching the test set.
- `calibration_curve` sorts the customers into five groups of equal size by predicted probability (`strategy="quantile"`), then compares the average predicted probability of each group with the share that actually churned. A calibrated model has the two rows almost equal.
- Plain logistic regression and tuned boosting are **well calibrated**: their mean prediction equals the churn rate, and each group is close. This is why the cost rule of Step 7 worked.
- `class_weight="balanced"` is a common reflex on imbalanced data (Chapter 7, section 7.13). It barely changes the ranking (similar ROC AUC), but it **inflates every probability**: an average of about 0.4 for a churn rate of 0.135. Any decision rule based on probabilities (the 0.05 threshold, revenue-at-risk forecasts) would be wrong. If you use class weights, you must tune the threshold again, and recalibrate the probabilities if they are used directly (`CalibratedClassifierCV`).
- The **Brier score** summarizes calibration and discrimination in one number (lower is better); the balanced model is clearly the worst.

## Step 9: The Final Test, Once

```python
from pathlib import Path

import joblib
from sklearn.metrics import average_precision_score

proba = churn_model.predict_proba(raw_test)[:, 1]
flagged = churn_model.predict(raw_test)
print(f"test ROC AUC          {roc_auc_score(y_test, proba):.3f}")
print(f"test avg precision    {average_precision_score(y_test, proba):.3f}   (churn rate {y_test.mean():.3f})")
print(f"customers flagged     {flagged.sum()} of {len(y_test)}")
print(f"profit on test set    {profit(y_test, flagged):,.0f} EUR")

rng = np.random.default_rng(0)
labels = y_test.to_numpy()
bootstrap = []
for _ in range(1000):
    rows = rng.integers(0, len(labels), len(labels))  # resample the test customers with replacement
    bootstrap.append(roc_auc_score(labels[rows], proba[rows]))
low, high = np.percentile(bootstrap, [2.5, 97.5])
print(f"95% bootstrap interval for the test ROC AUC: {low:.3f} to {high:.3f}")

Path("models").mkdir(exist_ok=True)
joblib.dump(churn_model, "models/churn_model.joblib")
```

**Expected output**

```text
test ROC AUC          0.825
test avg precision    0.486   (churn rate 0.134)
customers flagged     828 of 1250
profit on test set    11,860 EUR
95% bootstrap interval for the test ROC AUC: 0.792 to 0.860
```

**How it works**

- Every decision (features, model, hyperparameters, threshold) was made with the training data. The test set now answers one question: how well does this **whole procedure** work on customers it has never seen?
- The **bootstrap** resamples the 1,250 test customers with replacement 1,000 times and recomputes the ROC AUC each time. The range of the middle 95% of those values shows how much the score depends on which customers happened to be in the test set.
- Compare with cross-validation: the estimate of Steps 3 and 4 (0.808) lies inside the test interval (0.792 to 0.860), so the two agree. The interval is wide, about 0.07, because only 168 test customers churned. A test score somewhat above or below the cross-validation mean is normal; only a large drop would suggest a problem (leakage in the validation process, or a test set that differs from the training data).
- The model flags 828 of the 1,250 test customers: with a 5-euro call and a 500-euro customer, calling is cheap, so the threshold is low. If the retention team can only make 200 calls, the question changes to "which 200 customers?", and the right metric becomes precision at k, the share of churners among the top k scores. The mini-project uses it.
- **Do not go back.** If you now changed the model because of the test score, the test set would become one more validation set, and you would have no unbiased estimate left. Record the result and move on.
- The saved object includes the pipeline, the tuned boosting model and the threshold. Like the pipeline of Lesson 2.6, it needs `churn_data.py` to be importable when it is loaded.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Comparing models on a single validation split | Rankings change when the split changes | Cross-validation with mean and spread; paired comparison on the same folds |
| Plain `KFold` on imbalanced classes | Folds with different class rates, noisy scores | `StratifiedKFold` (or an integer `cv` with a classifier) |
| Tuning on the test set, even "just once" | Test score too optimistic; disappointment in production | Tune with cross-validation on training data; test once at the end |
| Reporting the best search score as the expected performance | Optimistic estimate (winner's curse) | Confirm on the test set, or use nested cross-validation |
| Uniform search ranges for learning rates and regularization | Most trials wasted on large values | `loguniform` for multiplicative parameters |
| Keeping the 0.5 threshold | Too few positives flagged, value lost | Tune the threshold on a business metric |
| Using `class_weight="balanced"` probabilities as real probabilities | Risks inflated about three times | Re-tune the threshold; recalibrate if probabilities are used |
| Changing the model after seeing the test score | No unbiased estimate left | Record the test result; any new idea needs new test data |

## Best Practices

- Decide the evaluation protocol (metrics, splitter, final test) before training the first model.
- Report every score as a mean and a standard deviation, and compare candidates on the same folds.
- Look at training scores as well as validation scores: the gap is a diagnosis.
- Use random search first, with log-uniform ranges; keep the number of trials proportional to the time you have.
- Tune thresholds on a metric the business recognizes (profit, cost, recall at a fixed workload).
- Check calibration whenever probabilities are used directly.
- Report the final test score with an uncertainty interval.

## Real-World Use Cases

- **Marketing and retention:** campaigns are sized from a tuned threshold or a fixed budget of contacts (precision at k), as in the mini-project.
- **Credit and insurance:** calibrated probabilities are required, because they feed prices and capital calculations, not only rankings.
- **LLM applications:** the same principles return in Week 13. Evaluation sets play the role of validation folds, prompt and retrieval changes are compared on the same examples (a paired comparison), and a held-out set prevents you from tuning your prompts to your benchmark.

## Knowledge Check

1. **KC 2.7.1** In Step 1, what do the training scores reveal that the validation scores alone do not?
2. **KC 2.7.2** Why is a paired comparison on the same folds more convincing than comparing two means and their standard deviations?
3. **KC 2.7.3** The best score of a random search is optimistic. Why, and how do you get an unbiased estimate?
4. **KC 2.7.4** A learning curve shows a small, stable gap between training and validation scores, both lower than you need. What should you try next, and what should you not spend time on?
5. **KC 2.7.5** A colleague trained the churn model with `class_weight="balanced"` and uses its probabilities to forecast revenue at risk. What is wrong, and how would you show it?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md)

## Further Reading

- [scikit-learn: Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) - splitters, `cross_validate`, and the iterators for grouped and time series data.
- [scikit-learn: Tuning the hyper-parameters of an estimator](https://scikit-learn.org/stable/modules/grid_search.html) - grid and random search, and the pipeline parameter syntax.
- [scikit-learn: Tuning the decision threshold for class prediction](https://scikit-learn.org/stable/modules/classification_threshold.html) - `TunedThresholdClassifierCV` with cost-sensitive scorers.
- [scikit-learn: Probability calibration](https://scikit-learn.org/stable/modules/calibration.html) - calibration curves and `CalibratedClassifierCV`.
- [scikit-learn: Validation curves](https://scikit-learn.org/stable/modules/learning_curve.html) - validation and learning curves.

> **Verification note:** every code block was executed on 2026-12-01 with scikit-learn 1.9.1; the outputs shown are the real outputs.
