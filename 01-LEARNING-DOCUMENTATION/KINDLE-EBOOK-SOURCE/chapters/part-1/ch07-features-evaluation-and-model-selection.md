# Chapter 7: Features, Evaluation and Model Selection

Chapter 6 described the algorithms. This chapter covers everything around them that decides whether a model is actually good: how raw data becomes features, how preprocessing is organized so that evaluation stays honest, which metrics measure what matters, how cross-validation and hyperparameter tuning work, how to diagnose a model's problems, and how to explain its behavior.

These skills transfer directly to AI engineering with language models. Choosing the right metric, protecting the test set, detecting leakage, analyzing errors by segment and reporting uncertainty are exactly the skills required to evaluate a RAG system or an agent in Part IV. The tools change; the discipline does not.

## 7.1 Features Are Where Knowledge Enters

A model can only learn from what it is given. **Feature engineering** is the process of turning raw data into features that make the patterns easy to learn. It is where domain knowledge enters a machine learning system, and it often improves results more than switching algorithms.

Typical feature engineering for business data includes:

- **Durations and recency from dates:** a signup date is rarely useful as such, but "months since signup" (tenure) and "days since last login" often are.
- **Ratios and rates:** "active users divided by purchased seats" says more about adoption than either number alone; "support tickets per month of tenure" is fairer than the raw count.
- **Aggregations over history:** number of logins in the last 30 days, average satisfaction over the last quarter, trend of usage (this month compared with the previous three).
- **Flags for meaningful conditions:** "has had a payment failure", "is on a monthly plan".
- **Transformations of skewed values:** the logarithm of revenue or of counts, so that a few huge values do not dominate (Chapter 3).
- **Text and other unstructured inputs:** lengths, keyword flags, or, increasingly, embeddings from a language model (Chapter 16).

Different models need different help. Linear models need features that relate roughly linearly to the target, and they need you to create interactions and curves explicitly. Tree ensembles discover non-linearities and interactions themselves, but still benefit from meaningful ratios and recency features, which are hard to assemble from raw columns with axis-aligned splits.

Every feature must be available **at prediction time**, computed the same way in training and in production. This simple rule is violated surprisingly often, and section 7.5 explains the consequences.

## 7.2 Encoding Categorical Variables

Most algorithms need numbers. Categorical features such as country, plan or industry must be **encoded**.

**One-hot encoding** creates one binary column per category: a `plan` column with values basic, pro and enterprise becomes three columns, exactly one of which is 1 for each customer. It makes no assumption about order, and it is the default choice for linear models with a moderate number of categories. In scikit-learn, `OneHotEncoder` can ignore categories that appear only at prediction time (`handle_unknown`), and group rare categories together (`min_frequency`), two essential settings in production, where new values always appear eventually.

**Ordinal encoding** maps categories to integers. It is correct when categories have a natural order (low, medium, high), and acceptable for tree models even without order, since trees can isolate any value with a few splits. For linear models, arbitrary integers would impose a false order and a false distance between categories.

**High-cardinality** features, with hundreds or thousands of distinct values (city, product identifier), make one-hot encoding produce huge, sparse tables. Options include grouping rare values, using the frequency of each value, and **target encoding**: replacing each category by the average target of the training examples in that category. Target encoding is powerful and dangerous: computed naively on the same data used for training, it leaks the target into the features. It must be computed with cross-fitting (scikit-learn's `TargetEncoder` does this internally) and with smoothing for rare categories.

Some models handle categories natively: scikit-learn's histogram gradient boosting, LightGBM and CatBoost can split on categorical features directly, often with better results than one-hot encoding.

## 7.3 Scaling Numerical Features

**Feature scaling** puts numerical features on comparable ranges. The two classic methods are:

- **Standardization** (`StandardScaler`): subtract the mean and divide by the standard deviation, so each feature has mean 0 and standard deviation 1.
- **Min-max scaling** (`MinMaxScaler`): map each feature to the range 0 to 1.

A third, **robust scaling**, uses the median and the interquartile range instead of the mean and standard deviation, which reduces the influence of outliers.

Whether scaling matters depends on the algorithm:

| Algorithm | Needs scaling? | Why |
|---|---|---|
| Linear and logistic regression with regularization | Yes | The penalty treats all coefficients equally |
| SVM, k-NN, K-Means, PCA | Yes | Based on distances or variances |
| Neural networks | Yes | Gradient descent converges much better |
| Decision trees, random forests, gradient boosting | No | Split thresholds ignore units |

Scaling parameters (means, standard deviations, minimums) are **learned from data**. They must be learned from the training data only and then applied, unchanged, to validation, test and production data. Learning them from the whole dataset is a form of leakage (section 7.5).

## 7.4 Missing Values in Models

Chapter 3 discussed missing values from a data-quality point of view. For modeling, the question is practical: most algorithms cannot accept missing values, so they must be **imputed** or handled natively.

**Simple imputation** replaces missing values by the median or the mean (numerical) or the most frequent value (categorical). It is fast and often good enough. **Indicator features** record which values were missing, so the model can learn whether missingness itself is informative; in the churn example of Week 1, an unanswered satisfaction survey is itself a signal. **Model-based imputation** predicts missing values from other features, which can help but adds complexity and risk.

Histogram-based gradient boosting handles missing values natively: during training, it learns for each split whether missing values should go left or right. This is often the simplest and best approach for tree models.

Whatever the method, imputation values are learned from the training data and applied to everything else, inside a pipeline.

## 7.5 Data Leakage

### What leakage is

**Data leakage** happens when information that would not be available at prediction time enters the training process. A model trained with leakage looks excellent in evaluation and fails in production. Leakage is one of the most common and most expensive mistakes in machine learning, because nothing crashes: the numbers are simply too good.

### The main forms

**Target leakage** uses a feature that is a consequence of the target, or that is only known after it. A churn model that uses "retention offer sent" as a feature looks brilliant, until you learn that retention offers are sent when a customer clicks "cancel subscription". The feature *encodes* the outcome. In the bank marketing dataset of this week's mini-project, the duration of the sales call is known only after the call, and its documentation explicitly says to exclude it from realistic models.

**Train-test contamination** happens when preprocessing is fitted on the whole dataset before splitting: scaling parameters, imputation values, selected features or target encodings computed with the test examples. The model has indirectly seen the test data.

**Temporal leakage** happens when data from the future is used to predict the past, for example with a random split of time-ordered data, or with features aggregated over a window that extends beyond the prediction date.

**Group leakage** happens when related examples (the same customer, the same patient, near-duplicate documents) are spread across training and test sets, so that the model recognizes entities instead of learning patterns.

### How to detect and prevent it

Be suspicious of results that are **too good**, of a single feature with overwhelming importance, and of large gaps between offline evaluation and production results. For every feature, ask: "When exactly is this value known, and would I have it at the moment I need the prediction?". Split by time or by group when the problem requires it. And put all preprocessing inside pipelines, which is the subject of the next section.

## 7.6 Pipelines

A **pipeline** chains preprocessing steps and a model into a single object that is fitted and used as a whole. In scikit-learn, `Pipeline` connects steps in sequence, and `ColumnTransformer` applies different preprocessing to different columns (for example scaling numerical columns and one-hot encoding categorical ones).

```text
 raw columns
   |-- numerical:   impute median -> scale
   |-- categorical: impute "missing" -> one-hot
   v
 model (e.g. logistic regression)
```

Pipelines bring three essential benefits:

1. **They prevent train-test contamination.** When you call `fit` on a pipeline with training data, every step learns its parameters from that data only. When you call `predict` on test data, the steps only apply what they learned. Used with cross-validation, the preprocessing is refitted inside each fold automatically.
2. **They guarantee identical processing in training and production.** The fitted pipeline is one object that you save and deploy; there is no separate preprocessing code to keep in sync, a classic source of production bugs called **training-serving skew**.
3. **They make experiments clean.** Hyperparameter search can tune preprocessing choices and model settings together.

> **In practice:** if you remember one rule from this chapter, make it this one: any step that learns from data (imputation, scaling, encoding, feature selection, resampling) belongs inside the pipeline, after the split.

## 7.7 Metrics for Regression

The metric must reflect what matters for the use of the predictions.

The **mean absolute error (MAE)** is the average absolute difference between prediction and truth, in the unit of the target ("our predictions of delivery time are off by 1.8 days on average"). It is easy to explain and treats all errors linearly.

The **mean squared error (MSE)** averages squared errors, which punishes large errors much more. Its square root, the **root mean squared error (RMSE)**, is back in the unit of the target. Choose RMSE when large errors are disproportionately costly. RMSE is always at least as large as MAE, and a big difference between them reveals a few large errors.

The **coefficient of determination, R squared**, compares the model's squared error with that of the baseline that always predicts the mean. An R squared of 1 is perfect; 0 means no better than the mean; it can be negative for models worse than the mean. It is convenient for comparing models on the same data, but not meaningful across different datasets.

The **mean absolute percentage error (MAPE)** expresses errors as percentages, which business users like, but it explodes when true values are close to zero and penalizes over-predictions and under-predictions asymmetrically. Use it with care.

Beyond a single number, look at the **residuals** (prediction errors): plot them against the predictions and against key features. Patterns in residuals reveal what the model misses, such as systematic underestimation of high values.

## 7.8 Metrics for Classification

### The confusion matrix

For binary classification, every prediction falls into one of four cells, called the **confusion matrix**:

| | Predicted positive | Predicted negative |
|---|---|---|
| **Actually positive** | True positive (TP) | False negative (FN) |
| **Actually negative** | False positive (FP) | True negative (TN) |

Every classification metric is computed from these four counts. Consider a churn model applied to 1,000 customers, of whom 100 actually churn. The model flags 150 customers, 70 of whom really churn. So TP = 70, FP = 80, FN = 30 and TN = 820.

### Accuracy and its trap

**Accuracy** is the share of correct predictions: (70 + 820) / 1,000 = 89%. That sounds good until you compute the baseline that predicts "no churn" for everyone: it is right for 900 customers, an accuracy of 90%. The useful model has *lower* accuracy than the useless one. On **imbalanced** problems, where one class is rare, accuracy is misleading; you need metrics that focus on the rare class.

### Precision, recall and F1

**Precision** is the share of predicted positives that are correct: 70 / 150, about 47%. It answers: "When the model raises an alert, how often is it right?". It matters when false positives are costly, for example when each alert triggers an expensive action.

**Recall** (also called sensitivity, or true positive rate) is the share of actual positives that are found: 70 / 100 = 70%. It answers: "Of all the churners, how many did we catch?". It matters when missing a positive is costly, as in fraud or disease detection.

Precision and recall pull in opposite directions: flagging more customers usually raises recall and lowers precision. The **F1 score** is their harmonic mean, a single number that is high only when both are reasonably high; here it is about 0.56. It is useful for comparing models, but it hides the business trade-off, which usually weighs false positives and false negatives very differently.

### Thresholds and curves

Classifiers output probabilities; the predicted class depends on a **threshold**. The default of 0.5 is arbitrary. The right threshold depends on the costs: if a retention call costs 5 euros and losing a customer costs 500, you should contact customers with a much lower churn probability than 0.5. Choosing the threshold is a business decision informed by the model, and scikit-learn can tune it on validation data against a chosen metric.

The calculation is simple. Suppose a retention call costs 5 euros, a lost customer is worth 500 euros, and a call saves one at-risk customer in five. Calling a customer with churn probability `p` saves, on average, `p * 0.2 * 500` euros and costs 5 euros. The call pays off when `p * 100 > 5`, that is, when `p` is above **0.05**. With these costs, the right threshold is 5%, not 50%. Change the assumptions (a more expensive action, a less effective one) and the threshold moves. This only works if the predicted probabilities are trustworthy, which is the question of calibration below.

Two curves describe the model across all thresholds:

- The **ROC curve** plots the true positive rate against the false positive rate (the share of negatives wrongly flagged). The **area under the ROC curve (ROC AUC)** measures how well the model **ranks** positives above negatives: 0.5 is random, 1.0 is perfect. Its interpretation is intuitive: it is the probability that a randomly chosen positive gets a higher score than a randomly chosen negative.
- The **precision-recall curve** plots precision against recall. Its summary, the **average precision** (PR AUC), is more informative than ROC AUC when positives are rare, because ROC AUC can look excellent while precision remains poor.

### Probabilities and calibration

When predicted probabilities are used directly, for example to compute expected revenue at risk, they must be **calibrated**: among customers with a predicted churn probability of 0.3, about 30% should actually churn. **Log loss** measures the quality of probabilities and punishes confident mistakes (Chapter 4). Some models, such as logistic regression, tend to be reasonably well calibrated; others, such as SVMs and some tree ensembles, may need recalibration.

### Multiclass metrics

For more than two classes, precision, recall and F1 are computed per class and then averaged. A **macro** average treats all classes equally, so poor performance on a small class is visible. A **weighted** average weights classes by their frequency. **Micro** averaging pools all decisions together. Report the per-class table as well: an average can hide a class that the model never gets right.

## 7.9 Cross-Validation

A single validation set gives a single, noisy estimate. **K-fold cross-validation** makes better use of the data: the training data is divided into `k` parts (folds), typically 5 or 10; the model is trained `k` times, each time on `k - 1` folds and validated on the remaining one; the `k` scores are averaged.

```text
 fold:     1      2      3      4      5
 run 1:  [val] [train][train][train][train]
 run 2:  [train][val] [train][train][train]
 run 3:  [train][train][val] [train][train]
 ...
```

Report the **mean and the standard deviation** of the scores. The standard deviation tells you how much the estimate varies with the data; if two models differ by less than that, the difference may not be real.

The splitting strategy must match the problem, as for simple splits (Chapter 5):

- **Stratified k-fold** keeps class proportions in each fold; it is the default for classification in scikit-learn.
- **Group k-fold** keeps all examples of a group (a customer, a patient) in the same fold.
- **Time series split** always validates on data that comes after the training data.

Cross-validation multiplies training time by `k`, which is fine for most tabular problems and prohibitive for large neural networks, where a single validation set is the norm.

## 7.10 Hyperparameter Tuning and Model Selection

**Parameters** are learned from data (coefficients, tree splits). **Hyperparameters** are set before training and control the learning process (regularization strength, tree depth, learning rate, number of neighbors). Tuning hyperparameters means trying several values and keeping the best according to cross-validation.

**Grid search** tries every combination of a list of values for each hyperparameter. It is exhaustive but grows exponentially with the number of hyperparameters. **Random search** samples combinations at random from ranges; for the same budget, it usually finds better values, because typically only a few hyperparameters really matter and random search tries more distinct values of each. More advanced methods, such as **Bayesian optimization** (available in libraries like Optuna), use the results of previous trials to choose the next ones.

Tuning has a trap of its own. If you try hundreds of configurations, the best cross-validation score is optimistically biased: some configurations win partly by luck. This is why the **test set must stay untouched until the end**. For a fully rigorous estimate of a tuned procedure, **nested cross-validation** runs the tuning inside each outer fold, at a higher computational cost.

Model selection is not only about the score. Between two models with similar performance, prefer the simpler, faster, cheaper and more interpretable one. Also consider robustness across segments, calibration, inference latency and maintenance cost.

## 7.11 Diagnosing a Model

When a model disappoints, three tools tell you why.

**Learning curves** plot training and validation scores as a function of the amount of training data. If both scores are low and close, the model underfits, and more data will not help; you need more capacity or better features. If there is a large gap that narrows as data grows, the model overfits, and more data is likely to help.

**Validation curves** plot training and validation scores as a function of one hyperparameter, such as tree depth or regularization strength. They show where underfitting turns into overfitting, which is the curve of Chapter 5 measured on your data.

**Error analysis** looks at the examples the model gets wrong. Group errors by segment (plan, country, channel, tenure) and compute metrics per segment. A model with good overall performance can be poor for an important group, such as new customers or a specific region. Looking at individual mistakes often reveals data problems (wrong labels, missing values with a pattern, a leaking feature) faster than any metric. In Part IV, the same practice, called failure analysis, is the core of improving LLM applications.

## 7.12 Explaining Models

Stakeholders want to know why a model predicts what it predicts, and regulators sometimes require it.

**Coefficients** of linear models explain predictions directly, when features are standardized and not strongly correlated.

**Impurity-based feature importance** of tree ensembles is fast but biased toward continuous and high-cardinality features, and it is computed on training data.

**Permutation importance** is more reliable: it measures how much a model's validation score drops when the values of one feature are randomly shuffled, breaking its relationship with the target. A large drop means the model relies heavily on that feature. It works with any model. Its main caveat: when two features are strongly correlated, shuffling one may barely hurt, because the model can use the other, so both can look unimportant.

**Partial dependence plots** show how the average prediction changes as one feature varies, revealing the shape of the learned relationship. **SHAP values** decompose each individual prediction into contributions of each feature, and have become a popular standard for explaining tree models, available through the `shap` library.

All of these explain **the model**, not the world. A feature that matters to the model is associated with the target in the training data; it is not necessarily a cause that you can act on (Chapter 4). If customers with many support tickets churn more, reducing the number of tickets by making support harder to reach will not keep them.

## 7.13 Imbalanced Data

Many important problems are **imbalanced**: fraud, churn, defects, rare diseases. Beyond choosing appropriate metrics (precision, recall, PR AUC instead of accuracy), several techniques help:

- **Class weights** make errors on the rare class count more in the loss (`class_weight="balanced"` in many scikit-learn models).
- **Threshold tuning** chooses the decision threshold that best fits the business costs, often a simpler and more effective approach than changing the training data.
- **Resampling** duplicates rare examples, removes common ones, or synthesizes new rare examples (for example with SMOTE). It must be applied only to training folds, inside the pipeline, and it often helps less than expected compared with class weights and threshold tuning.
- **Stratified splitting** ensures that validation and test sets contain enough rare examples to measure performance at all.

Collecting more examples of the rare class, when possible, remains the most effective approach of all.

## Key Takeaways

- Feature engineering turns domain knowledge into model inputs: recency, ratios, aggregations, flags and transformations; every feature must be computable at prediction time.
- Encode categories with one-hot (with handling of unknown and rare values), ordinal encoding when ordered, and cross-fitted target encoding for high cardinality; some boosting libraries handle categories natively.
- Scale features for linear models, SVMs, distance-based methods and neural networks, not for trees; learn scaling and imputation from training data only.
- Data leakage (target, train-test contamination, temporal, group) produces results that are too good to be true; ask when each feature is known, split correctly, and use pipelines.
- Pipelines fit every learned preprocessing step on training data only, guarantee identical processing in production, and make tuning clean.
- Regression: MAE is easy to explain, RMSE punishes large errors, R squared compares with the mean; inspect residuals.
- Classification: accuracy misleads on imbalanced data; use precision, recall, F1, ROC AUC and PR AUC, choose thresholds from business costs, and check calibration when probabilities are used.
- Cross-validation gives a mean and a spread; stratify, group or split by time as the problem requires; tune with random or grid search on cross-validation and keep the test set for the very end.
- Diagnose with learning curves, validation curves and error analysis by segment; explain with coefficients, permutation importance, partial dependence or SHAP, remembering that explanations describe the model, not causes.
- For imbalanced data, combine suitable metrics, class weights, threshold tuning and stratified splits.
