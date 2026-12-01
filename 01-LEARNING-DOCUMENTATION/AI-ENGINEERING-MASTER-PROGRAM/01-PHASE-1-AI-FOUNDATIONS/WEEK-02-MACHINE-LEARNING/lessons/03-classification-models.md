# Lesson 2.3: Classification: Logistic Regression, Decision Trees and SVMs

| | |
|---|---|
| **Week** | 2 - Machine Learning Fundamentals |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Lessons 2.1 and 2.2 |
| **Theory** | Ebook Chapter 6, sections 6.3, 6.4 and 6.7; Chapter 7, section 7.8 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch06-classical-machine-learning-algorithms.md#63-logistic-regression)) |
| **Code** | [`../code/lesson_03_classification.py`](../code/lesson_03_classification.py) · data: `code/data/customers.csv` |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Train a logistic regression classifier and read its probabilities, confusion matrix, precision, recall and ROC AUC.
2. Explain why accuracy misleads on imbalanced data, using a baseline.
3. Choose a decision threshold from business costs instead of using 0.5 by default.
4. Interpret logistic regression coefficients as odds ratios.
5. Train decision trees and an SVM, and recognize overfitting from the gap between training and test scores.

## Concept Recap

A classifier outputs, for each example, a probability of the positive class; a **threshold** turns it into a decision. **Logistic regression** computes a linear score and passes it through a sigmoid; its coefficients are changes in log-odds (Chapter 6, section 6.3). **Decision trees** ask a sequence of threshold questions; deep trees overfit. **SVMs** look for the widest margin between classes, with kernels for curved boundaries, and need scaled features. On **imbalanced** data, accuracy is misleading: you need precision (how many alerts are right), recall (how many positives are found) and ranking metrics such as ROC AUC (Chapter 7, section 7.8).

| Term | Definition |
|---|---|
| **Positive class** | The class you want to detect, here `churned = 1` |
| **Precision / recall** | Correct share of predicted positives / found share of actual positives |
| **ROC AUC** | Probability that a random churner gets a higher score than a random non-churner |
| **Odds ratio** | Factor by which the odds change when a feature increases by one unit (`exp(coefficient)`) |

## The Data

`customers.csv` describes 5,000 customers of the fictional SaaS company of Week 1, observed on 1 July 2026, and whether each cancelled in the following 90 days (`churned`). It was generated with a known structure (see `code/data/make_customers.py`), so you can check what the models recover. One column, `retention_offer_sent`, is set when a customer clicks "cancel": it is a consequence of churn and is **excluded** here; Lesson 2.6 shows what happens if you use it.

## Step 1: The Target and the Baseline

```python
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier

pd.set_option("display.width", 110)

customers = pd.read_csv("data/customers.csv", parse_dates=["signup_date"])
print(customers.shape, "| churn rate:", round(customers["churned"].mean(), 3))

baseline = DummyClassifier(strategy="most_frequent").fit(customers, customers["churned"])
print("accuracy of always predicting 'no churn':",
      round(baseline.score(customers, customers["churned"]), 3))
```

**Expected output**

```text
(5000, 19) | churn rate: 0.135
accuracy of always predicting 'no churn': 0.865
```

**How it works**

- About one customer in seven churns: the data is **imbalanced**.
- A model that predicts "no churn" for everybody is right for every customer who stays, so it reaches the accuracy printed above while finding zero churners. Any accuracy below that line means nothing, and even above it, accuracy is a poor guide. The rest of the lesson uses metrics that focus on churners.

## Step 2: Features and a Stratified Split

```python
from sklearn.model_selection import train_test_split

REFERENCE_DATE = pd.Timestamp("2026-07-01")


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Numerical features available on the reference date (no leakage, no identifiers)."""
    return pd.DataFrame({
        "tenure_months": (REFERENCE_DATE - df["signup_date"]).dt.days / 30.44,
        "is_monthly": (df["billing_cycle"] == "monthly").astype(int),
        "is_enterprise": (df["plan"] == "enterprise").astype(int),
        "seats": df["seats"],
        "monthly_fee": df["monthly_fee"],
        "active_users": df["active_users"],
        "logins_30d": df["logins_30d"],
        "features_used": df["features_used"],
        "last_login_days_ago": df["last_login_days_ago"],
        "onboarding_completed": df["onboarding_completed"].astype(int),
        "support_tickets_90d": df["support_tickets_90d"],
        "avg_first_response_min": df["avg_first_response_min"],
        "satisfaction_score": df["satisfaction_score"],
        "payment_failures_12m": df["payment_failures_12m"],
    })


X = prepare(customers)
y = customers["churned"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)
print("churn rate train / test:", round(y_train.mean(), 3), round(y_test.mean(), 3))
```

**Expected output**

```text
churn rate train / test: 0.135 0.134
```

**How it works**

- `prepare` derives tenure from the signup date and encodes two important categories as 0/1 flags. Lesson 2.6 replaces this hand-written function with a proper pipeline including all categorical columns.
- `stratify=y` keeps the same churn rate in both parts. With a rare class, an unstratified split can produce a test set with too few churners to measure anything reliably.
- Two columns contain missing values: response time (customers without tickets) and satisfaction (unanswered surveys). The model pipeline imputes them, with indicator columns, because their missingness carries information (Chapter 7, section 7.4).

## Step 3: Logistic Regression and the Confusion Matrix

```python
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

logistic = make_pipeline(
    SimpleImputer(strategy="median", add_indicator=True),
    StandardScaler(),
    LogisticRegression(C=1.0, max_iter=1000),
)
logistic.fit(X_train, y_train)

proba = logistic.predict_proba(X_test)[:, 1]
predicted = (proba >= 0.5).astype(int)
print("accuracy:", round((predicted == y_test).mean(), 3))
print("confusion matrix [[TN FP] [FN TP]]:\n", confusion_matrix(y_test, predicted))
print(classification_report(y_test, predicted, digits=3))
print("ROC AUC:", round(roc_auc_score(y_test, proba), 3))
```

**Expected output**

```text
accuracy: 0.868
confusion matrix [[TN FP] [FN TP]]:
 [[1072   10]
 [ 155   13]]
              precision    recall  f1-score   support

           0      0.874     0.991     0.929      1082
           1      0.565     0.077     0.136       168

    accuracy                          0.868      1250
   macro avg      0.719     0.534     0.532      1250
weighted avg      0.832     0.868     0.822      1250

ROC AUC: 0.775
```

**How it works**

- `predict_proba` returns one column per class; column 1 is the probability of churn. `predict` would apply the default threshold of 0.5 for you; applying it explicitly makes the decision visible.
- In scikit-learn's confusion matrix, rows are true classes and columns are predicted classes, in the order 0, 1: the bottom-right cell counts churners correctly flagged.
- At 0.5, accuracy barely moves compared with the baseline, and the classification report shows the real story: **recall for churners is low**. Because churn is rare, the model's probabilities rarely exceed 0.5, so it flags few customers.
- ROC AUC, which measures ranking across all thresholds, is clearly above 0.5: the model does rank churners above non-churners much more often than not. The ranking is useful; the 0.5 threshold is the problem.
- `C=1.0` is the inverse regularization strength (default L2). Since scikit-learn 1.8, the type of penalty is chosen with `l1_ratio` (0 for L2, 1 for L1); the old `penalty="l2"` argument is deprecated and now emits a warning.

## Step 4: Choosing the Threshold from Business Costs

```python
from sklearn.metrics import precision_score, recall_score

CALL_COST = 5.0          # euros per retention call
CUSTOMER_VALUE = 500.0   # euros lost when a customer churns
SAVE_RATE = 0.2          # share of called churners who stay


def expected_profit(y_true: pd.Series, flagged: np.ndarray) -> float:
    saved = (flagged & (y_true == 1)).sum() * SAVE_RATE * CUSTOMER_VALUE
    return saved - flagged.sum() * CALL_COST


for threshold in [0.5, 0.3, 0.2, 0.1, 0.05]:
    flagged = proba >= threshold
    print(f"threshold {threshold:<4}  flagged={flagged.sum():4d}  "
          f"precision={precision_score(y_test, flagged):.2f}  recall={recall_score(y_test, flagged):.2f}  "
          f"profit={expected_profit(y_test, flagged):7.0f} EUR")
```

**Expected output**

```text
threshold 0.5   flagged=  23  precision=0.57  recall=0.08  profit=   1185 EUR
threshold 0.3   flagged= 117  precision=0.50  recall=0.35  profit=   5215 EUR
threshold 0.2   flagged= 248  precision=0.36  recall=0.53  profit=   7660 EUR
threshold 0.1   flagged= 584  precision=0.23  recall=0.80  profit=  10580 EUR
threshold 0.05  flagged= 920  precision=0.17  recall=0.94  profit=  11200 EUR
```

**How it works**

- Lowering the threshold flags more customers: recall rises, precision falls. Neither number alone tells you what to do.
- The business does. With these assumptions (Chapter 7, section 7.8), a call is worth making when the churn probability is above `5 / (0.2 * 500) = 0.05`. The profit column confirms it: the lowest threshold earns the most, because a missed churner costs far more than an unnecessary call.
- This table was computed on the **test set** to keep the lesson short. In a real project, you choose the threshold on validation data (or with cross-validation, Lesson 2.7) and confirm on the test set once. The threshold is also only as good as the probabilities: if they were badly calibrated, the 0.05 rule would not apply.

## Step 5: Reading the Coefficients as Odds Ratios

```python
model = logistic[-1]
feature_names = logistic[:-1].get_feature_names_out(X.columns)
odds_ratios = pd.Series(np.exp(model.coef_[0]), index=feature_names).sort_values()
print("lowest odds ratios (protective):\n", odds_ratios.head(4).round(2).to_string())
print("highest odds ratios (risk):\n", odds_ratios.tail(4).round(2).to_string())
```

**Expected output**

```text
lowest odds ratios (protective):
 active_users     0.40
tenure_months    0.59
features_used    0.63
is_enterprise    0.90
highest odds ratios (risk):
 logins_30d              1.22
payment_failures_12m    1.29
last_login_days_ago     1.30
is_monthly              1.35
```

**How it works**

- Because features were standardized, each odds ratio is the factor by which the **odds** of churn are multiplied when the feature increases by one standard deviation, other features held constant. An odds ratio of 2 doubles the odds; 0.5 halves them.
- Most directions match the way the data was generated: monthly billing, payment failures and days since the last login increase risk; tenure and the number of features used decrease it.
- Not every coefficient is intuitive. `logins_30d` has an odds ratio above 1, as if more logins increased churn, while `active_users` is strongly protective. The two columns are almost the same information (their correlation is 0.90 on the training data), and the model splits their joint effect between them in a way that is hard to read: **multicollinearity** (Chapter 6, section 6.1). Never interpret one coefficient of a group of strongly correlated features in isolation.
- `missingindicator_...` columns come from `add_indicator=True`: they record that a value was missing. Here, having no response time means having no ticket at all, which is itself informative.
- Some real drivers are invisible to this model. The data was generated with **thresholds** (very low usage per active user) and **interactions** (new customers who skipped onboarding), which a linear score cannot represent from these columns. Trees can.

## Step 6: Decision Trees and Overfitting

```python
from sklearn.tree import DecisionTreeClassifier, export_text

for depth in [None, 4]:
    tree = make_pipeline(SimpleImputer(strategy="median"),
                         DecisionTreeClassifier(max_depth=depth, random_state=42))
    tree.fit(X_train, y_train)
    train_auc = roc_auc_score(y_train, tree.predict_proba(X_train)[:, 1])
    test_auc = roc_auc_score(y_test, tree.predict_proba(X_test)[:, 1])
    print(f"max_depth={depth!s:<5} depth reached={tree[-1].get_depth():2d}  "
          f"train AUC={train_auc:.3f}  test AUC={test_auc:.3f}")

small_tree = make_pipeline(SimpleImputer(strategy="median"),
                           DecisionTreeClassifier(max_depth=2, random_state=42)).fit(X_train, y_train)
print(export_text(small_tree[-1], feature_names=list(X.columns), decimals=1))
```

**Expected output**

```text
max_depth=None  depth reached=25  train AUC=1.000  test AUC=0.648
max_depth=4     depth reached= 4  train AUC=0.755  test AUC=0.749
|--- logins_30d <= 1.5
|   |--- monthly_fee <= 13.9
|   |   |--- class: 0
|   |--- monthly_fee >  13.9
|   |   |--- class: 1
|--- logins_30d >  1.5
|   |--- tenure_months <= 3.0
|   |   |--- class: 0
|   |--- tenure_months >  3.0
|   |   |--- class: 0
```

**How it works**

- An unrestricted tree grows until its leaves are pure: a perfect training AUC of 1.0 and a much lower test AUC. That gap is **overfitting** in its purest form.
- Limiting the depth to 4 gives up training performance and generalizes far better.
- `export_text` prints the tree's questions. A depth-2 tree is something you could hand to the retention team as a rule of thumb, and it is a great way to sanity-check what drives the target.
- Trees need no scaling, so the pipeline only imputes. (Scikit-learn trees can also handle missing values natively; imputing keeps the comparison with the other models simple.)

## Step 7: A Support Vector Machine

```python
import time

from sklearn.svm import SVC

svm = make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                    StandardScaler(), SVC(kernel="rbf", C=1.0, gamma="scale"))
start = time.perf_counter()
svm.fit(X_train, y_train)
elapsed = time.perf_counter() - start  # the exact time depends on your machine
print("SVM trained in less than 2 seconds:", elapsed < 2)
print("SVM ROC AUC:", round(roc_auc_score(y_test, svm.decision_function(X_test)), 3))
```

**Expected output**

```text
SVM trained in less than 2 seconds: True
SVM ROC AUC: 0.653
```

**How it works**

- The RBF kernel lets the SVM draw a curved boundary (Chapter 6, section 6.7). Scaling is mandatory: the kernel is based on distances.
- `SVC` does not output probabilities by default. Its `decision_function` returns signed distances to the boundary, which rank examples and are enough for ROC AUC. (`probability=True` adds an internal calibration step that is slow and sometimes inconsistent with the decisions.)
- With 3,750 training examples, the SVM trains in a fraction of a second. Its training time grows much faster than linearly with the number of examples, which is why kernel SVMs are rarely used beyond tens of thousands of rows.
- With default settings, this SVM ranks churners clearly worse than logistic regression. Two causes, both checked while preparing this lesson: several features are heavily skewed counts, and the RBF kernel's distances are dominated by their extreme values even after standardization (taking their logarithm first raises the AUC to about 0.73); and `C` and `gamma` are untuned (a smaller `gamma` alone reaches about 0.72). SVMs are sensitive to these choices, which is part of why they are less popular for tabular data today.

## Step 8: Comparing the Models

```python
depth4_tree = make_pipeline(SimpleImputer(strategy="median"),
                            DecisionTreeClassifier(max_depth=4, random_state=42)).fit(X_train, y_train)
scores = {
    "logistic regression": roc_auc_score(y_test, proba),
    "decision tree (depth 4)": roc_auc_score(y_test, depth4_tree.predict_proba(X_test)[:, 1]),
    "SVM (RBF)": roc_auc_score(y_test, svm.decision_function(X_test)),
}
for name, auc in sorted(scores.items(), key=lambda item: -item[1]):
    print(f"{name:<25} test ROC AUC = {auc:.3f}")
```

**Expected output**

```text
logistic regression       test ROC AUC = 0.775
decision tree (depth 4)   test ROC AUC = 0.749
SVM (RBF)                 test ROC AUC = 0.653
```

**How it works**

- All three models rank churners better than chance (0.5). Logistic regression and the depth-4 tree are close: on a single test set of 1,250 customers with 168 churners, a difference of 0.03 can be partly due to chance, which is why Lesson 2.7 replaces this single split with cross-validation and reports the spread. The untuned SVM is clearly behind, for the reasons given in Step 7.
- None of these single models captures every pattern in the data. Lesson 2.4 combines many trees, and Lesson 2.6 engineers features that let even the linear model see the thresholds and interactions.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Reporting accuracy on imbalanced data | "92% accurate" models that find nobody | Compare with the majority baseline; report precision, recall and AUC |
| Always using the 0.5 threshold | Low recall on rare classes | Choose the threshold from costs, on validation data |
| Choosing the threshold on the test set | Optimistic test results | Choose on validation or with cross-validation |
| Unstratified split with a rare class | Unstable, misleading test metrics | `stratify=y` |
| Reading `C` as regularization strength | Weak regularization when you wanted strong | Remember: small `C` means strong regularization |
| `penalty="l1"` from old tutorials | Deprecation warning in scikit-learn 1.8+ | `l1_ratio=1` (and a compatible solver such as `saga` or `liblinear`) |
| Unscaled features in an SVM | Poor results, slow training | Put a scaler in the pipeline |

## Best Practices

- Always print the majority-class baseline next to any accuracy.
- Prefer ranking metrics (ROC AUC, average precision) to compare models, and decision metrics (precision, recall, profit) to choose the threshold.
- Keep the business costs explicit in code, as named constants, so that the threshold can be recomputed when they change.
- Use a small tree as an explanation tool even when you deploy another model.

## Real-World Use Cases

- **Churn, fraud and lead scoring:** ranked lists with a business-chosen cut-off, as in Step 4.
- **Ticket routing:** a classifier sends support tickets to teams; the threshold decides when to route automatically and when to ask a human (Week 4 and the final project).
- **LLM guardrails:** small classifiers decide whether a request is safe or needs review (Week 15), with thresholds chosen for very high recall.

## Knowledge Check

1. **KC 2.3.1** The logistic regression has an accuracy close to the baseline but an ROC AUC well above 0.5. How can both be true?
2. **KC 2.3.2** In Step 4, why does the lowest threshold give the highest profit?
3. **KC 2.3.3** What does an odds ratio of 0.5 mean for a standardized feature?
4. **KC 2.3.4** The unrestricted tree has a training AUC of 1.0. Why is that a bad sign rather than a good one?
5. **KC 2.3.5** Why can you compute an ROC AUC from `decision_function` without probabilities?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md)

## Further Reading

- [scikit-learn: Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html) - every classification metric, with definitions.
- [scikit-learn: Tuning the decision threshold](https://scikit-learn.org/stable/modules/classification_threshold.html) - `TunedThresholdClassifierCV` and cost-sensitive learning.

> **Verification note:** every code block was executed on 2026-12-01 with scikit-learn 1.9.1; the outputs shown are the real outputs.
