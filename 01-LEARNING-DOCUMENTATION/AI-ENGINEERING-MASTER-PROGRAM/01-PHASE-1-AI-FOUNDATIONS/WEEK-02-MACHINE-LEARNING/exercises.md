# Week 2 Exercises

Exercises are grouped by lesson. The five **Core** exercises (2.1.1, 2.3.1, 2.4.1, 2.6.1, 2.7.1, about 2 h 35 min in total) are required: one per major skill of the week. The others are **Stretch**: do them in the 24-hour version of the week, or later as revision.

**Where to work.** Write your answers as scripts in your copy of the week's code folder, `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-02/lesson-code/` (see [code/README.md](code/README.md)), named after the exercise (`ex_2_1_1.py`, ...). There, your scripts can `import churn_data` and read `data/customers.csv` exactly like the lesson scripts. Run them with `uv run python ex_2_1_1.py`.

**Rules:** try each exercise for at least 20-30 minutes before opening a hint; open hints one at a time; compare with the [solutions](../../07-EXERCISE-SOLUTIONS/WEEK-02/exercise-solutions.md) only after you have a working answer or are truly stuck. In every exercise that uses the churn data, **never use the test set** unless the exercise asks for it: decisions are made with cross-validation on the training data.

---

## Lesson 2.1: The Machine Learning Workflow

### Exercise 2.1.1: The Workflow on a New Dataset · Core · 25 min

**Goal:** apply the complete workflow of Lesson 2.1 to data you have not seen, without the lesson in front of you.

Use the diabetes dataset shipped with scikit-learn (`sklearn.datasets.load_diabetes(return_X_y=True, as_frame=True)`, no download needed): 442 patients, 10 measurements, and a target that measures disease progression one year later.

1. Split the data 80/20 with `random_state=0`.
2. Compute the 5-fold cross-validated RMSE, on the training set only, of a mean baseline (`DummyRegressor`) and of `LinearRegression`. Print the mean and standard deviation of each.
3. Fit the linear model on the whole training set and report MAE, RMSE and R squared on the test set, once.
4. Write three sentences: how much better than the baseline is the model, is R squared good, and why is the test RMSE different from the cross-validated one?

**Acceptance criteria:** the training set has 353 rows; the linear model's cross-validated RMSE is at least 20 points below the baseline's; your test R squared is between 0.3 and 0.4.

<details>
<summary>Hint 1</summary>

`cross_val_score(model, X_train, y_train, cv=5, scoring="neg_root_mean_squared_error")` returns negative values: scikit-learn maximizes scores, so errors are negated. Put a minus sign in front.

</details>

<details>
<summary>Hint 2</summary>

The features look strange (small values around 0): they are already centered and scaled by the dataset's authors. You do not need a scaler for linear regression here.

</details>

### Exercise 2.1.2: Save, Reload, Predict · Stretch · 15 min

**Goal:** prove that a saved model gives exactly the same predictions in another program.

Write `train_and_save(path)` that fits the linear model of Exercise 2.1.1 and saves it with `joblib`, and `load_and_predict(path, X)` that loads it and returns a `pd.Series` of predictions with the same index as `X`. Call them from two different scripts.

**Acceptance criteria:** the predictions of the reloaded model are exactly equal (`np.array_equal`) to those of the model in memory, and the Series keeps the patients' index.

---

## Lesson 2.2: Regression

### Exercise 2.2.1: Regularization on Correlated Features · Stretch · 30 min

**Goal:** see what regularization does to coefficients when features are correlated.

On the diabetes data of Exercise 2.1.1, fit three pipelines (`StandardScaler` + model): `LinearRegression`, `RidgeCV(alphas=np.logspace(-3, 3, 13), cv=5)` and `LassoCV(cv=5, random_state=0, max_iter=10_000)`. Print a table with one column per model: the 10 coefficients, the test RMSE and the chosen alpha (`model.alpha_`).

Then look at `s1` and `s2` (two cholesterol measurements, strongly correlated: compute their correlation).

**Acceptance criteria:** your table shows which coefficients change most between the models and which coefficient Lasso sets to zero; you can explain why the test RMSE barely changes although some coefficients change a lot.

<details>
<summary>Hint</summary>

`pipeline[-1].coef_` gives the coefficients of the last step. When two features carry almost the same information, many combinations of their coefficients give the same predictions; plain least squares picks one of them more or less arbitrarily.

</details>

### Exercise 2.2.2: What the Residuals Say · Stretch · 30 min

**Goal:** practice residual analysis, and find a data problem with it.

Use the California housing data and the split of Lesson 2.1 (`test_size=0.2, random_state=42`), with the `StandardScaler` + `LinearRegression` pipeline.

1. Compute the residuals (actual minus predicted) on the test set.
2. Group the test districts into 5 bins of equal size by predicted value (`pd.qcut`) and compute, for each bin, the range of predictions, the mean residual, and the share of districts at the cap of Lesson 2.2 (actual value of 5.0 or more).
3. Find the maximum of the target and count how many districts have exactly that value.

**Acceptance criteria:** you can name one impossible value and one value outside the range of the data that the linear model predicts, and explain what the large number of districts at the cap means for any model trained on this data.

<details>
<summary>Hint</summary>

Look at the smallest prediction of the first bin and at the largest prediction of the last bin, then at `y.max()`, `(y >= 5.0).sum()` and `(y == y.max()).sum()`.

</details>

---

## Lesson 2.3: Classification

### Exercise 2.3.1: Metrics by Hand · Core · 30 min

**Goal:** know exactly what each classification metric computes.

1. Write `confusion_counts(y_true, y_pred) -> dict` that returns `TP`, `FP`, `FN` and `TN` using NumPy only (no scikit-learn). It must raise `ValueError` if the two arrays have different shapes.
2. Write `metrics_from_counts(TP, FP, FN, TN) -> dict` that returns accuracy, precision, recall and F1. When a ratio is undefined (division by zero, for example precision when nothing is predicted positive), return 0.0.
3. Check your functions on the worked example of Chapter 7, section 7.8 (TP = 70, FP = 80, FN = 30, TN = 820).
4. Check them against `sklearn.metrics.confusion_matrix`, `precision_score`, `recall_score` and `f1_score` on 500 random labels and predictions (`np.random.default_rng(0).integers(0, 2, 500)`).

**Acceptance criteria:** for the chapter example, you get accuracy 0.89, precision 0.467, recall 0.70 and F1 0.56; on the random arrays, your values equal scikit-learn's; `confusion_counts([1, 0], [1, 0, 1])` raises `ValueError`.

<details>
<summary>Hint 1</summary>

Convert both inputs to boolean arrays: `actual = np.asarray(y_true).astype(bool)`. Then `TP = np.sum(actual & predicted)`, and `~` negates.

</details>

<details>
<summary>Hint 2</summary>

`confusion_matrix(y_true, y_pred).ravel()` returns the counts in the order TN, FP, FN, TP.

</details>

### Exercise 2.3.2: A Tree for the Retention Team · Stretch · 20 min

**Goal:** turn a model into rules a business team can use.

On the churn data with `prepare` and `split` from `churn_data`, train a depth-2 decision tree (with a median imputer in front). Print its rules with `export_text`, then compute the number of **test** customers and their actual churn rate in each leaf (use `tree.apply`).

**Acceptance criteria:** a table with one row per leaf (4 rows, 1,250 customers in total); you can write the rules as two or three sentences for the retention team, and you can explain why one of the leaves predicts "no churn" although its customers churn more than half the time.

---

## Lesson 2.4: Ensembles

### Exercise 2.4.1: When Importance Lies · Core · 30 min

**Goal:** see how correlated features share, and hide, their importance.

Start from the early-stopping boosting model and the data of Lesson 2.4 (`prepare`, `split`).

1. Write `with_noisy_copy(X, seed)` that adds a column `logins_30d_copy` equal to `logins_30d` plus normal noise with standard deviation 0.5. Apply it to the training set (seed 0) and the test set (seed 1).
2. Fit the model and compute permutation importance on the test set (ROC AUC, 10 repeats, `random_state=42`). Compare the importance of `logins_30d` with its value in Lesson 2.4 (0.113).
3. Compute **drop-column importance**: the 5-fold cross-validated ROC AUC on the training data with all columns, without `logins_30d`, without the copy, and without both.

**Acceptance criteria:** a short table for each experiment, and an explanation of why each of the two twins looks unimportant on its own although removing both costs about 0.03 of ROC AUC.

<details>
<summary>Hint</summary>

Use the cross-validation splitter of Lesson 2.4, `StratifiedKFold(n_splits=5, shuffle=True, random_state=0)`, and `X_train.drop(columns=[...])` for each variant. Permutation importance asks "how much does the model suffer if this column becomes noise?"; drop-column importance asks "how much does the model need this column, given all the others?"

</details>

### Exercise 2.4.2: Watch Early Stopping Work · Stretch · 25 min

**Goal:** see the training and validation losses that early stopping uses.

Fit the early-stopping model of Lesson 2.4 with `scoring="loss"` and plot `train_score_` and `validation_score_` (multiplied by -1, because scikit-learn stores the negative log loss) against the iteration number. Mark the iteration with the best validation loss. Save the chart to `figures/early_stopping.png`.

**Acceptance criteria:** the chart shows the training loss decreasing steadily while the validation loss flattens; you can say how many iterations after the best one training stopped, why, and whether the final model uses the trees added after the best iteration.

---

## Lesson 2.5: Clustering

### Exercise 2.5.1: K-Means Without Scaling · Stretch · 25 min

**Goal:** see concretely why distance-based methods need scaled features.

Take the six behavior columns of Lesson 2.5, Step 1, and run `KMeans(n_clusters=4, n_init=10, random_state=42)` on the **raw** columns (no logarithm, no scaling). Compare the resulting labels with the lesson's clusters using `adjusted_rand_score`, and print the standard deviation of each raw column and the median of each column per cluster, with the size of each cluster.

**Acceptance criteria:** you can name the column that decides the clusters, explain why from the standard deviations, and say what the four clusters actually represent.

### Exercise 2.5.2: Explain the Clusters with a Tree · Stretch · 20 min

**Goal:** describe clusters with simple rules.

Recompute the lesson's four clusters, then train a `DecisionTreeClassifier(max_depth=3, random_state=0)` to predict the cluster label from the six **raw** behavior columns. Print the share of customers whose cluster the tree predicts correctly and the rules.

**Acceptance criteria:** the tree reproduces more than 80% of the labels, and you can match its first two levels of rules to the cluster descriptions of Lesson 2.5.

---

## Lesson 2.6: Features and Pipelines

### Exercise 2.6.1: Find a Feature in the Data · Core · 40 min

**Goal:** practice the two halves of feature engineering: checking availability, and finding signal.

**Part A, availability review (10 min).** The prediction is made on 1 July 2026 for the following 90 days. A colleague proposes five new columns. For each, decide whether it can be used, and why:

1. `days_since_last_payment_failure`, computed from the billing history.
2. `cancellation_reason`, from the form customers fill in when they cancel.
3. `support_tickets_next_30d`, the number of tickets opened in July 2026.
4. `nps_score_q2`, the answer to a satisfaction survey sent in April 2026.
5. `total_logins_lifetime`, computed from the login table in the data warehouse export of 1 December 2026.

**Part B, find signal (30 min).**

1. On the **training** data, compute the churn rate by decile of `logins_per_active_user` (use `add_features`, then `pd.qcut(..., 10)`). Where does the churn rate jump? Refine the table with your own interval edges around that point (`pd.cut`).
2. In a module `my_features.py`, write `with_low_usage(df)`, which calls `add_features` and adds a 0/1 column `low_usage` for the customers below the threshold you found. Write also `with_ratios(df)`, which adds two ideas of your own or these two: `fee_per_seat` (monthly fee divided by seats) and `tickets_per_active_user`.
3. Compare logistic regression with the features of Lesson 2.6, with the ratios, and with the flag, on the folds of Lesson 2.7 (`StratifiedKFold(n_splits=5, shuffle=True, random_state=0)`). `build_pipeline` accepts the feature function as its `features` argument: `build_pipeline(BASE_NUMERIC + ENGINEERED + ["low_usage"], LogisticRegression(max_iter=2000), features=with_low_usage)`.

**Acceptance criteria:** Part A: a one-line decision and reason per column. Part B: a table of the five fold scores of each feature set, and a decision for each new feature using the paired comparison of Lesson 2.7, Step 4.

<details>
<summary>Hint 1 (Part A)</summary>

For each column, ask: "On 1 July 2026, could I compute exactly this value?" Watch for columns that are computed correctly but **too late**.

</details>

<details>
<summary>Hint 2 (Part B)</summary>

The rate jumps in the first decile. Try edges such as `[-0.01, 0.99, 1.49, 1.99, 2.0, 2.49, 2.99, 3.5, 40]`: the value 2.0 exactly deserves its own interval.

</details>

<details>
<summary>Hint 3 (Part B)</summary>

The feature functions must live in a module (`my_features.py`), not in your script, for the same reason as `add_features` (Lesson 2.6, Step 7) if you ever save the pipeline. For cross-validation alone, a function in the script would work.

</details>

### Exercise 2.6.2: Target Encoding · Stretch · 30 min

**Goal:** try the encoder for high-cardinality categories.

Copy the `ColumnTransformer` of Lesson 2.6 and replace `OneHotEncoder` with `TargetEncoder()` followed by a `StandardScaler`. Compare its cross-validated ROC AUC and its number of model inputs with the one-hot version.

**Acceptance criteria:** a two-row table (mean, standard deviation, number of inputs), and an explanation of when target encoding would be the better choice, and why `TargetEncoder` uses cross fitting in `fit_transform`.

<details>
<summary>Hint</summary>

Do not pass `random_state` or `shuffle` to `TargetEncoder`: both are deprecated since scikit-learn 1.9. If you need shuffled internal folds, pass a splitter: `TargetEncoder(cv=StratifiedKFold(5, shuffle=True, random_state=0))`.

</details>

---

## Lesson 2.7: Evaluation and Model Selection

### Exercise 2.7.1: Precision at k · Core · 30 min

**Goal:** evaluate a model the way a team with limited capacity uses it.

The retention team can call only 10% of the customers each quarter. The metric that matters is **precision at k**: the share of actual churners among the k customers with the highest scores.

1. Write `precision_at_k(y_true, scores, k) -> float` with NumPy. It raises `ValueError` if `k` is not between 1 and the number of customers.
2. Write `precision_at_top_share(y_true, scores, share=0.1)`, which uses k = 10% of the customers it receives, and turn it into a scorer: `make_scorer(precision_at_top_share, response_method="predict_proba", share=0.1)`.
3. Compare logistic regression and the tuned boosting model of Lesson 2.7 (rerun its search, Step 3) with this scorer, on the same five folds, and print the fold-by-fold table.

**Acceptance criteria:** `precision_at_k([1, 0, 1, 0, 0], [0.9, 0.8, 0.7, 0.2, 0.1], 3)` returns 0.667; the table shows both models on the same folds; you can say how many churners each model finds, on average, among the 75 customers called per validation fold.

<details>
<summary>Hint</summary>

`np.argsort(-scores)[:k]` gives the positions of the k highest scores. With `response_method="predict_proba"`, the scorer passes your function the probability of the positive class.

</details>

### Exercise 2.7.2: Does Tuning C Help Logistic Regression? · Stretch · 20 min

**Goal:** predict the result of a search before running it.

Before running anything, write down your prediction, using the training and validation scores of Lesson 2.7, Step 1. Then search `logisticregression__C` with `loguniform(1e-3, 1e2)`, 20 trials, on the folds of Lesson 2.7, and print all trials sorted by `C`.

**Acceptance criteria:** the sorted table, and an explanation of the result that refers to the learning curve of Lesson 2.7, Step 5.

### Exercise 2.7.3: Nested Cross-Validation · Stretch · 30 min

**Goal:** measure the optimism of a tuned score.

1. Run the random search of Lesson 2.7, Step 3 with `n_iter=10` on all training data, and note `best_score_`.
2. Estimate the whole tuning **procedure** with nested cross-validation: pass the (unfitted) search object to `cross_val_score` with an outer `StratifiedKFold(n_splits=5, shuffle=True, random_state=1)`.

**Acceptance criteria:** both numbers, the five outer scores, and an explanation of why the nested estimate is the more honest one and why it costs about five times more.

<details>
<summary>Hint</summary>

The outer loop calls `fit` on the search object for each outer training set, so the search runs five times, each time on four-fifths of the data, and is scored on the remaining fifth, which it never saw. Expect about a minute of computation.

</details>
