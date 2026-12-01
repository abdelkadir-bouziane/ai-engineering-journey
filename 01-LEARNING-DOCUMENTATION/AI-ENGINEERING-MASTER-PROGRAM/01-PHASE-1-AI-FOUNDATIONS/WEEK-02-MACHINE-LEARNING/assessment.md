# Week 2 Assessment

| | |
|---|---|
| **Time** | 90 minutes |
| **Points** | 100 (pass: 70) |
| **Allowed** | Your own notes and the official scikit-learn documentation. Not the lessons, not the solutions, not an AI assistant. |
| **Answers** | [07-EXERCISE-SOLUTIONS/WEEK-02/assessment-answers.md](../../07-EXERCISE-SOLUTIONS/WEEK-02/assessment-answers.md) (after you finish) |

Take the assessment in one sitting, as if it were a technical test. Then score yourself honestly with the answer key and the rubric, and record the score in the progress tracker. Every wrong answer points to a section to revise.

---

## Part A: Concepts (10 questions, 2 points each)

Choose one answer per question.

**A1.** A script fits a `StandardScaler` on the whole dataset, then runs 5-fold cross-validation of a logistic regression on the scaled data. What is the problem?

- a) None: scaling does not use the target, so it cannot leak
- b) Train-test contamination: statistics of the validation folds were used to transform the training folds
- c) Target leakage: the scaler learns the target's mean
- d) Scaling is useless for logistic regression

**A2.** On a fraud dataset with 2% fraudulent transactions, a model reaches 98% accuracy. What can you conclude?

- a) The model is excellent
- b) The model overfits
- c) Nothing yet: a model that always predicts "not fraud" also has 98% accuracy
- d) The model needs more features

**A3.** Which statement is correct?

- a) Adding trees to a random forest does not increase overfitting; adding boosting iterations can
- b) Adding trees to a random forest increases overfitting; adding boosting iterations does not
- c) Both increase overfitting in the same way
- d) Neither can overfit, because both are ensembles

**A4.** Which model can set coefficients exactly to zero, and therefore select features?

- a) Ridge regression (L2 penalty)
- b) Ordinary least squares
- c) None of them; only trees select features
- d) Lasso regression (L1 penalty)

**A5.** A classifier has a ROC AUC of 0.5 on the test set. What does it mean?

- a) It ranks positives above negatives no better than random
- b) It is right half of the time
- c) Its threshold should be 0.5
- d) Its precision is 0.5

**A6.** You must predict next month's sales of each store from three years of history. How should you split the data for evaluation?

- a) Randomly, stratified by store
- b) By store: some stores in the test set only
- c) By time: train on the past, evaluate on the most recent months
- d) Any split works if you use cross-validation

**A7.** Why sample the learning rate from `loguniform(0.001, 0.3)` rather than from a uniform distribution in a random search?

- a) The search runs faster
- b) scikit-learn requires it
- c) Small learning rates are always better
- d) The effect of the learning rate is multiplicative, so orders of magnitude should be explored evenly

**A8.** You run K-Means on two columns, annual income (in euros) and age (in years), without scaling. What happens?

- a) Nothing: K-Means scales internally
- b) The clusters are driven almost entirely by income
- c) The clusters are driven almost entirely by age
- d) K-Means fails with an error

**A9.** A feature has a permutation importance close to zero. Which interpretation is correct?

- a) The model does not need this feature, given the others; a correlated feature may carry the same information
- b) The feature has no relationship with the target
- c) The feature should be removed from the data warehouse
- d) The model is broken

**A10.** You retrain a classifier with `class_weight="balanced"` on imbalanced data. Its ROC AUC barely changes. What else changes?

- a) Nothing
- b) The model becomes calibrated
- c) The predicted probabilities are inflated for the rare class, so a threshold or probability-based decision tuned before is no longer valid
- d) Training becomes deterministic

---

## Part B: Short Answers (5 questions, 6 points each)

Answer each in five to eight sentences, or with a short calculation.

**B1.** Explain the bias-variance trade-off using the depth of a decision tree as the example. What would the training and validation scores look like for a depth of 1, for the best depth, and for a depth of 20?

**B2.** A learning curve gives these ROC AUCs:

| Training examples | 500 | 1,000 | 2,000 | 4,000 |
|---|---|---|---|---|
| Training score | 0.99 | 0.97 | 0.95 | 0.94 |
| Validation score | 0.68 | 0.72 | 0.76 | 0.79 |

Diagnose the model and recommend two actions, in order of priority.

**B3.** A colleague's fraud model reaches a cross-validated ROC AUC of 0.99, much higher than any published result on similar data. List three checks you would run, and what each one would reveal.

**B4.** A bank considers calling customers at risk of leaving. A call costs 20 euros, a customer who leaves costs 400 euros in lost profit, and a call keeps one at-risk customer in four. Above which predicted churn probability is a call worth it? Show the calculation, and state the assumption about the model that this rule requires.

**B5.** With cross-validation, model A scores 0.812 +/- 0.015 and model B 0.806 +/- 0.018 (ROC AUC). Model B is a logistic regression; model A is gradient boosting. What would you do before choosing, and what else besides the score would you consider?

---

## Part C: Practical Task (50 points, about 50 minutes)

### Context

A data scientist who has left the company wrote the script below for the churn data of this week (`customers.csv`, Lessons 2.3 to 2.7: 5,000 customers, the prediction is made on 1 July 2026 for the next 90 days). The script prints a test accuracy of 0.922 and a test ROC AUC of 0.888, and concludes that the model is ready for production. Your manager wants to know whether to believe it.

```python
import pandas as pd
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from churn_data import load_customers

df = load_customers()
y = df["churned"]
X = pd.get_dummies(df.drop(columns=["churned", "signup_date"]), dtype=float)
X = X.fillna(X.mean())
X = pd.DataFrame(StandardScaler().fit_transform(X), columns=X.columns)
selector = SelectKBest(f_classif, k=30).fit(X, y)
X = X.loc[:, selector.get_support()]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=1)

best_c, best_auc = None, 0.0
for c in [0.01, 0.1, 1, 10, 100]:
    model = LogisticRegression(C=c, max_iter=2000).fit(X_train, y_train)
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    if auc > best_auc:
        best_c, best_auc = c, auc

model = LogisticRegression(C=best_c, max_iter=2000).fit(X_train, y_train)
print(f"test accuracy = {accuracy_score(y_test, model.predict(X_test)):.3f}")
print(f"test ROC AUC = {best_auc:.3f}")
print("The model is ready for production.")
```

### Requirements

1. **Review (18 points).** List the mistakes in the script. For each one, give the line, explain why it is a mistake, and say whether it makes the reported numbers too optimistic. There are at least six. (Hint: run the script and look at the shape of `X` after `get_dummies`, and at the names of the selected columns.)
2. **Corrected script (20 points).** Write `fixed_churn.py` that answers the same question correctly: only columns available on 1 July 2026; a stratified train/test split; every learned preprocessing step inside a pipeline; the value of `C` chosen by cross-validation on the training set; a baseline; the test set used once; metrics suitable for imbalanced data. Run it from your copy of the week's code folder.
3. **Decision threshold (6 points).** The retention team calls the customers the model flags. A call costs 5 euros, a lost customer 500 euros, and a call keeps one at-risk customer in five. Choose the decision threshold with a method that does not use the test set, and report the expected profit on the test set at that threshold.
4. **Answer to the manager (6 points).** In five sentences or fewer: can we believe the original numbers, what are the honest numbers, and is the model ready for production?

### Scoring rubric (50 points)

| Criterion | Points |
|---|---|
| Review: at least six real mistakes, each explained, with its effect on the numbers | 18 |
| Corrected script: no leaking or identifier columns, pipeline, stratified split, cross-validated choice of `C`, baseline, single test evaluation | 14 |
| Corrected script: metrics beyond accuracy (ROC AUC and average precision or precision/recall), code readable and runnable | 6 |
| Threshold chosen without the test set, with the business costs, and the profit reported | 6 |
| Answer to the manager: correct, honest, short | 6 |
