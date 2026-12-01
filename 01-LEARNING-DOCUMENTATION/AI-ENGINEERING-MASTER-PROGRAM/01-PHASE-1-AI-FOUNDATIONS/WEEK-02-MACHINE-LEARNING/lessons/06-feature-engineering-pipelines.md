# Lesson 2.6: Feature Engineering and Preprocessing Pipelines

| | |
|---|---|
| **Week** | 2 - Machine Learning Fundamentals |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Lessons 2.3 and 2.4 |
| **Theory** | Ebook Chapter 7, sections 7.1 to 7.6 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch07-features-evaluation-and-model-selection.md#71-features-are-where-knowledge-enters)) |
| **Code** | [`../code/lesson_06_features_pipelines.py`](../code/lesson_06_features_pipelines.py) |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Engineer features from domain knowledge (durations, ratios, flags) and check that each is available at prediction time.
2. Build a complete preprocessing pipeline with `ColumnTransformer`: imputation, scaling, one-hot encoding and pass-through columns.
3. Measure the effect of feature engineering with cross-validation.
4. Recognize and demonstrate target leakage and train-test contamination.
5. Save a pipeline and use it on raw, imperfect new data, including unseen categories.

## Concept Recap

**Feature engineering** turns raw columns into inputs that make patterns easy to learn: recency, ratios, flags for meaningful conditions (Chapter 7, section 7.1). Every preprocessing step that **learns from data** (imputation values, scaling statistics, encodings, selected features) must be fitted on training data only; a **pipeline** guarantees it, including inside cross-validation, and makes production use identical to training. **Data leakage** gives results that are too good to be true: **target leakage** uses information that only exists after the outcome, and **train-test contamination** fits preprocessing on data that includes the evaluation data (Chapter 7, sections 7.5 and 7.6).

| Term | Definition |
|---|---|
| **`ColumnTransformer`** | Applies different preprocessing to different groups of columns |
| **`FunctionTransformer`** | Wraps a plain function so it can be a pipeline step |
| **`handle_unknown="ignore"`** | One-hot encoding that ignores categories never seen in training |
| **`min_frequency`** | Groups rare categories into one "infrequent" column |
| **Feature availability** | The moment at which a feature's value is known |

## Step 1: Which Columns Can You Use?

```python
import pandas as pd

from churn_data import load_customers, split

pd.set_option("display.width", 120)
customers = load_customers()
y = customers["churned"]
raw = customers.drop(columns=["churned"])
raw_train, raw_test, y_train, y_test = split(raw, y)

availability = {
    "customer_id": "identifier: never a feature",
    "signup_date": "known: derive tenure from it",
    "retention_offer_sent": "set AFTER the customer clicks 'cancel': target leakage",
}
for column in raw.columns:
    print(f"{column:<24} {availability.get(column, 'known on the reference date')}")
```

**Expected output**

```text
customer_id              identifier: never a feature
signup_date              known: derive tenure from it
plan                     known on the reference date
billing_cycle            known on the reference date
seats                    known on the reference date
monthly_fee              known on the reference date
country                  known on the reference date
industry                 known on the reference date
active_users             known on the reference date
logins_30d               known on the reference date
features_used            known on the reference date
last_login_days_ago      known on the reference date
onboarding_completed     known on the reference date
support_tickets_90d      known on the reference date
avg_first_response_min   known on the reference date
satisfaction_score       known on the reference date
payment_failures_12m     known on the reference date
retention_offer_sent     set AFTER the customer clicks 'cancel': target leakage
```

**How it works**

- Before engineering anything, ask of **every** column: "Is this value known at the moment the prediction is made?" Here, the prediction is made on 1 July 2026, for the following 90 days.
- Identifiers carry no generalizable information; dates must be turned into durations; and `retention_offer_sent` is recorded by the CRM when a customer starts cancelling, so it is a consequence of the target. This review takes ten minutes and prevents the most expensive mistake of the field.
- `split` gives the same customers in the training and test sets as in Lessons 2.3 to 2.5, but now with all raw columns.

## Step 2: Engineer Features from Domain Knowledge

The feature function lives in `code/churn_data.py` (Step 7 explains why it must be in a module rather than in the script):

```python skip
def add_features(df: pd.DataFrame) -> pd.DataFrame:
    tenure = (REFERENCE_DATE - df["signup_date"]).dt.days / 30.44
    return df.assign(
        tenure_months=tenure,
        logins_per_active_user=df["logins_30d"] / df["active_users"].clip(lower=1),
        active_share=df["active_users"] / df["seats"],
        new_without_onboarding=((tenure < 3) & ~df["onboarding_completed"]).astype(int),
        unhappy_heavy_support=((df["support_tickets_90d"] >= 3) & (df["satisfaction_score"] <= 2)).astype(int),
        inactive_two_weeks=(df["last_login_days_ago"] > 14).astype(int),
    )
```

```python
from churn_data import add_features

engineered = add_features(raw_train)
new_columns = ["tenure_months", "logins_per_active_user", "active_share",
               "new_without_onboarding", "unhappy_heavy_support", "inactive_two_weeks"]
print(engineered[new_columns].describe().T[["mean", "50%", "max"]].round(2))
```

**Expected output**

```text
                         mean    50%    max
tenure_months           20.91  21.06  41.66
logins_per_active_user   5.53   5.00  31.50
active_share             0.62   0.66   1.00
new_without_onboarding   0.04   0.00   1.00
unhappy_heavy_support    0.01   0.00   1.00
inactive_two_weeks       0.07   0.00   1.00
```

**How it works**

Each feature encodes a hypothesis a customer-success manager would recognize:

- **Tenure** replaces a date with a duration.
- **Logins per active user** measures intensity of use, independent of team size. Raw logins grow with the number of seats, so a big account with mediocre usage and a small account with intense usage look the same without it.
- **Active share** measures adoption: how many of the purchased seats are used.
- **New without onboarding**, **unhappy heavy support** and **inactive two weeks** are flags for situations known to precede cancellations. They express **thresholds and interactions** that a linear model cannot build by itself from the raw columns (Lesson 2.3, Step 5).
- `add_features` is a pure function from a DataFrame to a DataFrame: easy to test, and usable as a pipeline step in the next step.

## Step 3: One Pipeline from Raw Data to Predictions

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

BASE_NUMERIC = ["seats", "monthly_fee", "active_users", "logins_30d", "features_used",
                "last_login_days_ago", "support_tickets_90d", "avg_first_response_min",
                "satisfaction_score", "payment_failures_12m", "tenure_months"]
ENGINEERED = ["logins_per_active_user", "active_share", "new_without_onboarding",
              "unhappy_heavy_support", "inactive_two_weeks"]
CATEGORICAL = ["plan", "billing_cycle", "country", "industry"]


def build_pipeline(numeric: list[str], model) -> object:
    preprocess = ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  StandardScaler()), numeric),
        ("categorical", make_pipeline(SimpleImputer(strategy="constant", fill_value="missing"),
                                      OneHotEncoder(handle_unknown="ignore", min_frequency=20)),
         CATEGORICAL),
        ("flags", "passthrough", ["onboarding_completed"]),
    ])
    return make_pipeline(FunctionTransformer(add_features), preprocess, model)


pipeline = build_pipeline(BASE_NUMERIC + ENGINEERED, LogisticRegression(max_iter=2000))
pipeline.fit(raw_train, y_train)
names = pipeline[1].get_feature_names_out()
print(len(names), "model inputs, for example:", list(names[:3]), "...", list(names[-3:]))
```

**Expected output**

```text
39 model inputs, for example: ['numeric__seats', 'numeric__monthly_fee', 'numeric__active_users'] ... ['categorical__industry_retail', 'categorical__industry_tech', 'flags__onboarding_completed']
```

**How it works**

- The pipeline takes the **raw** DataFrame. Step one adds the engineered columns; step two, the `ColumnTransformer`, sends each group of columns to its own preprocessing; step three is the model. Columns not listed in the `ColumnTransformer` (identifiers, the signup date, the leaking column) are dropped by default, which is exactly what you want.
- Numerical columns are imputed with the median (plus indicator columns for those that had missing values) and standardized. Categorical columns get an explicit `"missing"` category, then one-hot encoding that tolerates unseen categories and groups rare ones (fewer than 20 customers) into an "infrequent" column.
- Every statistic (medians, means, standard deviations, the list of categories) was learned from `raw_train` only, during `fit`.
- `get_feature_names_out` lists the columns the model actually receives, useful for debugging and for reading coefficients.

## Step 4: Does Feature Engineering Help?

```python
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)


def boosting():
    return HistGradientBoostingClassifier(learning_rate=0.05, max_iter=1000, max_leaf_nodes=15,
                                          early_stopping=True, validation_fraction=0.15,
                                          n_iter_no_change=30, random_state=42)


for model_name, make_model in [("logistic regression", lambda: LogisticRegression(max_iter=2000)),
                               ("gradient boosting", boosting)]:
    for features_name, numeric in [("base features", BASE_NUMERIC),
                                   ("+ engineered", BASE_NUMERIC + ENGINEERED)]:
        scores = cross_val_score(build_pipeline(numeric, make_model()), raw_train, y_train,
                                 cv=cv, scoring="roc_auc")
        print(f"{model_name:<20} {features_name:<14} ROC AUC = {scores.mean():.3f} +/- {scores.std():.3f}")
```

**Expected output**

```text
logistic regression  base features  ROC AUC = 0.757 +/- 0.021
logistic regression  + engineered   ROC AUC = 0.791 +/- 0.018
gradient boosting    base features  ROC AUC = 0.790 +/- 0.018
gradient boosting    + engineered   ROC AUC = 0.797 +/- 0.023
```

**How it works**

- The comparison uses cross-validation on the training data, with the entire pipeline (feature creation and preprocessing included) refitted inside each fold.
- The engineered features improve logistic regression much more than gradient boosting. Boosting can approximate thresholds and interactions with its trees; the linear model cannot, unless you give them to it. With good features, the simple, interpretable model becomes competitive with the ensemble, a common outcome in practice and a strong argument for investing in features before complex models.
- For boosting, the gain (0.790 to 0.797) is smaller than the fold-to-fold spread (about 0.02), so this experiment cannot tell whether it is real. Ratios such as logins per active user are hard to assemble from axis-aligned splits, so a small gain is plausible, but you would need more data or repeated cross-validation to claim it.

## Step 5: Target Leakage, Demonstrated

```python
leaky_pipeline = build_pipeline(BASE_NUMERIC + ENGINEERED + ["retention_offer_sent"],
                                LogisticRegression(max_iter=2000))
leaky_scores = cross_val_score(leaky_pipeline, raw_train, y_train, cv=cv, scoring="roc_auc")
print(f"with retention_offer_sent: ROC AUC = {leaky_scores.mean():.3f}")

leaky_pipeline.fit(raw_train, y_train)
coefficients = pd.Series(leaky_pipeline[-1].coef_[0], index=leaky_pipeline[1].get_feature_names_out())
print("largest coefficient:", coefficients.abs().idxmax(), round(coefficients.abs().max(), 2))
```

**Expected output**

```text
with retention_offer_sent: ROC AUC = 0.915
largest coefficient: numeric__retention_offer_sent 1.31
```

**How it works**

- One leaking column lifts the ROC AUC far above anything the legitimate features achieve. Nothing crashes, no warning appears: the score is simply too good.
- The coefficients point to it: the leaking column has the largest coefficient of all the model's inputs. A single feature that matters more than any legitimate one, combined with a score that jumps, is the classic signature of leakage.
- In production, the model would be useless: when it must predict, nobody has clicked "cancel" yet, so the feature is always false for the customers you want to find. This is why the availability review of Step 1 comes first.

## Step 6: Train-Test Contamination, Demonstrated

```python
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif

rng = np.random.default_rng(0)
noise = pd.DataFrame(rng.normal(size=(len(y_train), 2000)))  # 2,000 columns of pure noise

selected_on_everything = SelectKBest(f_classif, k=20).fit(noise, y_train).transform(noise)
wrong = cross_val_score(LogisticRegression(max_iter=2000), selected_on_everything, y_train,
                        cv=cv, scoring="roc_auc")
right = cross_val_score(make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression(max_iter=2000)),
                        noise, y_train, cv=cv, scoring="roc_auc")
print(f"select features, then cross-validate: ROC AUC = {wrong.mean():.3f}")
print(f"selection inside the pipeline:        ROC AUC = {right.mean():.3f}")
```

**Expected output**

```text
select features, then cross-validate: ROC AUC = 0.653
selection inside the pipeline:        ROC AUC = 0.519
```

**How it works**

- The data is 2,000 columns of random numbers: there is **nothing** to learn, so the honest ROC AUC is about 0.5.
- In the first version, the 20 columns most correlated with churn are selected using **all** training rows, then cross-validation evaluates a model on them. The validation folds took part in the selection: by chance, among 2,000 noise columns, some are correlated with churn in these specific rows, and the evaluation rewards that coincidence. The result is a model that "predicts" from pure noise.
- In the second version, selection happens inside the pipeline, so in each fold it only sees the training part. The score falls back to chance, the truth.
- Feature selection is the most dramatic case, but the same mechanism applies to every step that learns from data: imputation, scaling, target encoding, resampling. Put them all inside the pipeline.

## Step 7: Save the Pipeline, Use It on Messy New Data

```python
from pathlib import Path

import joblib

Path("models").mkdir(exist_ok=True)
joblib.dump(pipeline, "models/churn_pipeline.joblib")
production_model = joblib.load("models/churn_pipeline.joblib")

new_customers = raw_test.head(3).copy()
new_customers.loc[new_customers.index[0], "country"] = "PT"         # never seen in training
new_customers.loc[new_customers.index[1], "industry"] = None         # missing
new_customers.loc[new_customers.index[2], "satisfaction_score"] = None
risk = production_model.predict_proba(new_customers)[:, 1]
print(pd.DataFrame({"customer_id": new_customers["customer_id"], "churn_risk": risk.round(3)}).to_string(index=False))
```

**Expected output**

```text
customer_id  churn_risk
    C-10867       0.138
    C-12392       0.034
    C-12280       0.068
```

**How it works**

- The saved object contains everything: feature creation, imputation values, scaling statistics, the category lists and the model.
- One subtlety: `joblib` (like Python's `pickle`) saves **functions by reference** (module and name), not their code. This is why `add_features` lives in `churn_data.py`. Defined directly in a script or a notebook, it would belong to the module `__main__`, and loading the pipeline in another program (your API server, a batch job) would fail with an error saying the function cannot be found. Keep every custom function used in a pipeline in an importable module, deployed together with the model. Production code passes raw rows and gets probabilities; there is no separate preprocessing to keep in sync, which eliminates **training-serving skew** (Chapter 7, section 7.6).
- The pipeline survives the realities of production data: a country never seen in training (all its one-hot columns are simply zero), a missing industry (the `"missing"` category), a missing satisfaction score (median plus indicator).
- Without `handle_unknown="ignore"`, the first row would raise an error in production, the day a customer from a new country signs up.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Using a column without asking when it is known | Spectacular offline scores, useless model | Availability review of every column |
| Preprocessing with pandas before splitting | Train-test contamination | All learned steps inside the pipeline |
| Feature selection before cross-validation | "Signal" found in pure noise | Selection inside the pipeline |
| One-hot encoding without `handle_unknown` | Crash on the first unseen category in production | `handle_unknown="ignore"` (and `min_frequency` for rare values) |
| Separate preprocessing code for training and serving | Training-serving skew, silent wrong predictions | Save and deploy the whole pipeline |
| Engineering features with information from the future | Leakage disguised as a clever feature | Compute every feature from data before the reference date |

## Best Practices

- Write feature engineering as pure functions and test them.
- Start a project with a column availability table; review it with someone who knows the business process.
- Compare "base" and "engineered" feature sets with the same cross-validation.
- Treat any single dominant feature as a leakage suspect until proven innocent.
- Deploy pipelines, never bare models.

## Real-World Use Cases

- **Credit scoring and fraud:** strict availability rules (only information known at application time) are regulatory requirements.
- **Recommendation and ranking:** feature pipelines compute user and item features identically offline and online.
- **LLM applications:** the same discipline applies to retrieval pipelines (Week 7): the text preprocessing used to build an index must be exactly the one applied to queries.

## Knowledge Check

1. **KC 2.6.1** Why does feature engineering help logistic regression more than gradient boosting in Step 4?
2. **KC 2.6.2** How would you detect target leakage in a project you inherit from someone else?
3. **KC 2.6.3** Explain, step by step, how pure noise produced a ROC AUC well above 0.5 in Step 6.
4. **KC 2.6.4** What happens, in the pipeline of Step 7, to a customer from a country never seen in training?
5. **KC 2.6.5** What is training-serving skew, and how does saving the whole pipeline prevent it?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md)

## Further Reading

- [scikit-learn: Pipelines and composite estimators](https://scikit-learn.org/stable/modules/compose.html) - `Pipeline`, `ColumnTransformer`, `FunctionTransformer`.
- [scikit-learn: Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html) - data leakage and inconsistent preprocessing, with examples.

> **Verification note:** every code block was executed on 2026-12-01 with scikit-learn 1.9.1; the outputs shown are the real outputs.
