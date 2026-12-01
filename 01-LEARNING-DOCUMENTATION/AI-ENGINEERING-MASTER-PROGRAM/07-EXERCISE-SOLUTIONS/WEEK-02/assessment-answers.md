# Week 2 Assessment: Answer Key

> Score yourself honestly. For Part B, give full points only if your answer contains the key ideas listed; partial points for partial answers. For Part C, use the rubric of the assessment.

## Part A

| Question | Answer | Explanation |
|---|---|---|
| A1 | b | The scaler's means and standard deviations were computed with the validation folds included. The effect is usually small for scaling, but the principle matters: the same mistake with feature selection or target encoding is dramatic (Lesson 2.6, Step 6) |
| A2 | c | The majority baseline also scores 98%. Accuracy is the wrong metric for rare classes; look at precision, recall, average precision or ROC AUC |
| A3 | a | Forest trees are independent and averaged: more trees only reduce variance. Boosting trees are added sequentially to correct errors, so with too many iterations the model fits noise; early stopping limits it |
| A4 | d | The L1 penalty has a corner at zero, so the optimum often puts coefficients exactly at zero. Ridge shrinks without zeroing |
| A5 | a | ROC AUC is the probability that a random positive gets a higher score than a random negative; 0.5 is chance. It says nothing about accuracy or the threshold |
| A6 | c | The model will predict the future; a random split lets it learn from data after the period it is evaluated on, and hides the drift that will happen in production (mini-project, M6) |
| A7 | d | Going from 0.001 to 0.01 matters as much as from 0.03 to 0.3; a uniform distribution would spend almost all trials above 0.03 |
| A8 | b | Income varies by tens of thousands, age by tens: Euclidean distances are dominated by income (Exercise 2.5.1) |
| A9 | a | Permutation importance measures what the **model** relies on. A correlated feature can take over (Exercise 2.4.1); a low importance does not prove that there is no relationship |
| A10 | c | Class weights change the loss, which shifts probabilities up for the rare class while barely changing the ranking (Lesson 2.7, Step 8) |

## Part B

**B1 (6 points).** Key ideas: bias is error from a model too simple to represent the pattern; variance is error from sensitivity to the particular training sample. A depth-1 tree has high bias: training and validation scores are both low and close. As depth grows, the training score rises steadily; the validation score rises, peaks at the best depth (where the two errors balance), then falls. A depth-20 tree has high variance: a near-perfect training score and a validation score well below the peak, with a large gap. The best depth is chosen on validation data, with a validation curve or cross-validation (Lesson 2.7, Step 6 showed the peak at depth 3 to 4 for the churn data).

**B2 (6 points).** The model **overfits** (high variance): the training score is near 1 and the gap with validation is large. The gap narrows as data grows and the validation score is still rising (0.76 to 0.79 for the last doubling), so the curve has not converged. Actions, in order: (1) **more data**, if it can be obtained, because the curve says it will help; (2) **regularize** or reduce capacity (shallower trees, larger leaves, stronger penalty, early stopping), which is cheaper and usually possible right away. Not useful: a more complex model, which would widen the gap. (Accept the two actions in either order if justified: data collection may be impossible or slow.)

**B3 (6 points).** Any three, each with what it reveals:

- **Feature availability review:** for every feature, when is it known? Reveals target leakage, such as a "chargeback" or "account frozen" column set after the fraud was detected.
- **Feature importance and single-feature models:** if one feature alone gives almost the full score, it is a leakage suspect.
- **Pipeline audit:** is every learned preprocessing step (selection, encoding, resampling such as SMOTE) inside the cross-validation? Reveals contamination.
- **Split audit:** are transactions of the same card or customer in both training and validation folds (use `GroupKFold`), and is the split in time order? Reveals group or temporal leakage.
- **Duplicates:** identical or near-identical transactions across folds inflate scores.
- **Time-split evaluation:** train on older months, test on the newest one; a large drop reveals that the random split was optimistic.

**B4 (6 points).** Calling a customer with churn probability `p` saves on average `p * 0.25 * 400 = 100 * p` euros and costs 20 euros. The call is worth it when `100 * p > 20`, that is, **p > 0.2**. The rule assumes that the predicted probabilities are **calibrated** (among customers predicted at 0.2, about 20% really leave) and that the effect of a call is the same for every customer. If the probabilities are not calibrated, choose the threshold empirically on validation data (for example with `TunedThresholdClassifierCV` and a profit scorer).

**B5 (6 points).** Key ideas: the difference (0.006) is much smaller than the standard deviations, so the two means alone do not show a real difference. Before choosing: (1) compare the two models **fold by fold on the same folds** (paired comparison) and, if needed, with repeated cross-validation; (2) look at the metric that matches the use (precision at k, profit at the chosen threshold, calibration if probabilities are used), not only ROC AUC. Beyond the score: interpretability (logistic regression coefficients can be explained to the business and to regulators), simplicity and maintenance, training and inference cost, robustness to drift (a linear model degraded less in the mini-project's time split), and calibration. With an equal score, prefer the simpler model.

## Part C

The reference code is in [code/assessment/](code/assessment/): `flawed_churn.py` (the script of the assessment), `fixed_churn.py` and 3 tests.

```bash
cd 07-EXERCISE-SOLUTIONS/WEEK-02/code/assessment
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" python fixed_churn.py
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" pytest -p no:cacheprovider test_fixed_churn.py
```

### 1. Review (18 points: 3 per mistake, up to six)

Line numbers refer to the script in the assessment (line 1 is `import pandas as pd`).

| Line | Mistake | Effect on the reported numbers |
|---|---|---|
| 12 | `retention_offer_sent` is kept as a feature. It is set when a customer starts cancelling: **target leakage** | Strongly optimistic: removing only this column drops the script's test ROC AUC from 0.888 to 0.743 |
| 12 | `customer_id` is one-hot encoded: `X` has **5,031 columns**, 5,000 of which identify single customers. Identifiers are never features | Optimistic through line 15: 16 of the 30 "selected features" are customer IDs, chosen because those customers churned |
| 12 | `signup_date` is dropped instead of being turned into tenure, an important feature | Pessimistic (information lost) |
| 13, 14 | Mean imputation and scaling are fitted on **all** rows, test rows included, outside any pipeline: **train-test contamination**; and nothing is saved for production, so new data cannot be transformed the same way | Slightly optimistic; in production, training-serving skew |
| 15, 16 | Feature selection uses the labels of **all** rows, test rows included: **contamination**, the mechanism of Lesson 2.6, Step 6. With the identifier columns, it selects customers whose labels are in the test set | Optimistic: about +0.014 ROC AUC on top of the leak in this run |
| 18 | The split is not stratified (`stratify=y` missing) | Noisier estimate (the test churn rate is 12.6% instead of 13.5%) |
| 20 to 25 | `C` is chosen by its **test** score: the test set becomes a validation set | Optimistic, and no unbiased estimate is left (here the effect of `C` is tiny, but the protocol is wrong) |
| 28 | **Accuracy** on imbalanced data, without a baseline: always predicting "no churn" scores 0.874 on this test set, so 0.922 is not impressive | Misleading |
| 28, 30 | The default threshold of 0.5 is used and the model is declared "ready for production" without a business metric, a threshold choice or a check of calibration | The model's value for the retention campaign is unknown |

Full points require the leak (`retention_offer_sent`), the identifier, the selection before the split, and the test-set tuning; the others complete the six.

### 2. Corrected script (20 points)

The essential parts of `fixed_churn.py`:

```python
EXCLUDED = ["customer_id", "retention_offer_sent", "signup_date"]  # identifier, leakage, raw date


def load_features() -> tuple[pd.DataFrame, pd.Series]:
    df = load_customers()
    X = df.assign(tenure_months=(REFERENCE_DATE - df["signup_date"]).dt.days / 30.44)
    return X.drop(columns=[*EXCLUDED, "churned"]), df["churned"]


def build_pipeline(C: float = 1.0) -> Pipeline:
    preprocess = ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()),
         NUMERIC),
        ("categorical", make_pipeline(SimpleImputer(strategy="constant", fill_value="missing"),
                                      OneHotEncoder(handle_unknown="ignore")), CATEGORICAL),
        ("flags", "passthrough", FLAGS),
    ])
    return make_pipeline(preprocess, LogisticRegression(C=C, max_iter=2000))

# in main():
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, stratify=y, random_state=1)
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
search = GridSearchCV(build_pipeline(), {"logisticregression__C": [0.01, 0.1, 1, 10, 100]},
                      cv=cv, scoring="roc_auc").fit(X_train, y_train)
model = TunedThresholdClassifierCV(search.best_estimator_, scoring=make_scorer(profit), cv=cv)
model.fit(X_train, y_train)
```

Output:

```text
16 input columns; baseline CV ROC AUC 0.500
  C = 0.01   CV ROC AUC 0.765 +/- 0.032
  C = 0.1    CV ROC AUC 0.763 +/- 0.033
  C = 1.0    CV ROC AUC 0.764 +/- 0.034
  C = 10.0   CV ROC AUC 0.764 +/- 0.034
  C = 100.0  CV ROC AUC 0.764 +/- 0.034
chosen C = 0.01, threshold = 0.060
test ROC AUC 0.751, average precision 0.342 (churn rate 0.134)
flagged 963 of 1250 customers, expected profit 10,985 EUR
```

Your numbers depend on your feature choices: a cross-validated ROC AUC between about 0.75 and 0.80 is correct (the engineered features of Lesson 2.6 reach about 0.79). A score above 0.85 means a leak is still there. `C` barely matters, as Lesson 2.7 and Exercise 2.7.2 found.

### 3. Threshold (6 points)

`TunedThresholdClassifierCV` with a profit scorer, on the training set only, chooses 0.060; the cost rule of Chapter 7 gives `5 / (0.2 * 500) = 0.05`. Both are acceptable if the method does not use the test set. At this threshold the campaign calls 963 of the 1,250 test customers, because calls are cheap compared with a lost customer; the expected profit on the test set is 10,985 euros. (If the team cannot make that many calls, the question becomes "which customers first?", and precision at k is the metric.)

### 4. Answer to the manager (6 points)

Example: "No, the original numbers cannot be believed: the model used a column that is only filled in when a customer is already cancelling, it learned individual customer IDs, and it was tuned on its own test set. Built correctly, the model has a ROC AUC of about 0.75 to 0.76 (0.5 is random, 1.0 perfect): it ranks customers usefully but far from perfectly. With the campaign's costs, calling the customers above a 6% risk would bring an expected net gain of about 11,000 euros per 1,250 customers on the test data. It can go to a pilot campaign, with monitoring, but not be presented as 89% accurate."
