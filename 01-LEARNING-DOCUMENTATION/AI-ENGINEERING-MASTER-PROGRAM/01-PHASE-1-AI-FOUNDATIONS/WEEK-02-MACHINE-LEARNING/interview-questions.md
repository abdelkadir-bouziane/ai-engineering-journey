# Week 2 Interview Questions

Practice these **out loud**, in two minutes or less each, before opening the model answer. AI engineering interviews ask classical machine learning questions even for LLM roles: they test whether you can evaluate a model honestly, which is the same skill as evaluating an LLM application. Labels: *Fundamental* (any AI engineering interview), *Intermediate* (most mid-level interviews), *Advanced* (senior or specialized interviews).

---

### 1. Explain the bias-variance trade-off · Fundamental

<details>
<summary>Model answer</summary>

The error of a model on new data comes from two main sources besides irreducible noise. **Bias** is error from wrong or too simple assumptions: a linear model on a curved relationship misses it whatever the data. **Variance** is error from sensitivity to the particular training sample: a very deep tree memorizes noise and changes completely with a different sample. Increasing capacity (depth, features, iterations) lowers bias and raises variance, so validation error is U-shaped, and we pick the capacity at the bottom with validation data. In practice: training and validation scores both low means high bias (add capacity or better features); a high training score with a big gap means high variance (regularize, simplify, or add data). Regularization, early stopping and ensembles are tools to move along this trade-off.

**What the interviewer is looking for:** both error sources, the U-shaped validation curve, and how to diagnose each case from training and validation scores.

</details>

### 2. What is data leakage, and how do you prevent it? · Fundamental

<details>
<summary>Model answer</summary>

Leakage is information in training or evaluation that will not be available when the model is used, so offline scores are too good. Two main forms. **Target leakage:** a feature that is a consequence of the target, such as a "retention offer sent" flag that is set when a customer starts cancelling, or a call duration that is only known once the call has ended. **Train-test contamination:** preprocessing fitted on data that includes the evaluation data, such as feature selection or scaling before cross-validation. Also temporal leakage (random splits of time-ordered data) and group leakage (the same customer in training and test). Prevention: a column availability review ("when is this value known?"), every learned step inside a pipeline, splits that match how the model will be used (by time, by group), and suspicion toward any single dominant feature or a score that is too good.

**Looking for:** concrete examples, pipelines, and the availability question.

</details>

### 3. How do you evaluate a classifier on imbalanced data? · Fundamental

<details>
<summary>Model answer</summary>

Accuracy is misleading: with 2% positives, predicting "negative" always gives 98%. I start from how the model will be used. If it ranks cases for a team with a limited capacity, precision at k (and lift) is the business metric. To compare models across thresholds, ROC AUC measures ranking, and average precision (the area under the precision-recall curve) focuses on the rare class and is more informative when positives are rare. At the operating point, precision and recall, or better, an expected cost or profit computed from the confusion matrix. If probabilities are used directly, calibration (log loss, Brier score, calibration curves). Always with a baseline, stratified cross-validation, and a mean and spread rather than a single number.

**Looking for:** the accuracy trap, metric chosen from the use case, average precision, thresholds and costs.

</details>

### 4. Random forest or gradient boosting: how do they differ, and which would you start with? · Intermediate

<details>
<summary>Model answer</summary>

Both are ensembles of decision trees. A **random forest** trains deep trees independently on bootstrap samples with random feature subsets and averages them; averaging reduces variance, so more trees never overfit, and it works well with little tuning. **Gradient boosting** adds small trees sequentially, each fitting the errors of the current ensemble, scaled by a learning rate; it reduces bias and is usually the most accurate model on tabular data, but more iterations can overfit, so it needs early stopping and some tuning (learning rate, tree size, regularization). In practice I start with a strong baseline (logistic or linear regression), then histogram-based gradient boosting with early stopping, which is fast, handles missing values and categories natively in scikit-learn, and is hard to beat. I keep the simpler model if the difference is within the cross-validation noise.

**Looking for:** independent versus sequential trees, variance versus bias reduction, early stopping, a pragmatic default.

</details>

### 5. What is cross-validation, and when should you not use plain k-fold? · Fundamental

<details>
<summary>Model answer</summary>

K-fold cross-validation splits the training data into k folds, trains k times on k-1 folds and evaluates on the remaining one, and reports the mean and standard deviation of the k scores. It uses data efficiently and shows how noisy an estimate is, which matters when comparing models. Plain random k-fold is wrong when examples are not independent: for **time-ordered** data use a time-based split (`TimeSeriesSplit`, or train on the past and validate on the latest period), because production always predicts the future; for **grouped** data (several rows per customer or patient) use `GroupKFold` so a group never appears on both sides; for **classification**, use stratified folds to keep class proportions. And for large deep learning models, k trainings are too expensive, so a single validation set is the norm. The test set stays outside cross-validation, for one final estimate.

**Looking for:** mean and spread, time and group splits, stratification, the cost argument.

</details>

### 6. L1 versus L2 regularization · Fundamental

<details>
<summary>Model answer</summary>

Both add a penalty on the size of the coefficients to the loss, controlled by a strength hyperparameter (`alpha` in scikit-learn's Ridge and Lasso, `C` as its inverse in logistic regression). **L2 (Ridge)** penalizes squared coefficients: it shrinks all of them smoothly and spreads weight among correlated features, which stabilizes models with multicollinearity. **L1 (Lasso)** penalizes absolute values: its corner at zero sets some coefficients exactly to zero, so it performs feature selection, but among correlated features it picks one somewhat arbitrarily, so the selected list must be interpreted with care. Elastic net mixes both. Features must be scaled, otherwise the penalty treats features differently depending on their units. The strength is chosen by cross-validation.

**Looking for:** shrinkage versus sparsity, correlated features, scaling, cross-validated strength.

</details>

### 7. How do you choose the decision threshold of a classifier? · Intermediate

<details>
<summary>Model answer</summary>

The default 0.5 is arbitrary. The threshold should come from the costs of the decision. Example: a retention call costs 5 euros, a lost customer 500, and a call saves one at-risk customer in five; calling someone with churn probability p is worth it when p × 0.2 × 500 > 5, so p > 0.05. That rule assumes calibrated probabilities. The robust approach is empirical: compute the business metric (profit, cost, or recall at a fixed workload) for many thresholds on validation data or with cross-validation, which scikit-learn's `TunedThresholdClassifierCV` does with a custom scorer, then confirm on the test set once. The profit curve is often flat near its maximum, so the precise value matters less than not using 0.5. If capacity is fixed (200 calls), the threshold is simply the score of the 200th customer, and precision at k is the metric.

**Looking for:** costs, the calculation, calibration, tuning without the test set.

</details>

### 8. What does it mean for a model to be calibrated, and when does it matter? · Intermediate

<details>
<summary>Model answer</summary>

A model is calibrated when its probabilities match observed frequencies: among cases predicted at 0.3, about 30% are positive. It matters whenever probabilities are used as numbers rather than only for ranking: expected revenue at risk, cost-based thresholds, pricing, combining models, or showing a risk to a user. Check it with a calibration curve (predicted versus observed rate per bin) on held-out or out-of-fold predictions, and with the Brier score or log loss. Logistic regression is often well calibrated; some models are not, and techniques such as class weights or resampling deliberately distort probabilities: in the course's churn example, `class_weight="balanced"` kept the ranking but tripled the average predicted probability. Fixes: recalibration with `CalibratedClassifierCV` on held-out data, or avoiding the distortion. Distribution drift also breaks calibration, so it must be monitored.

**Looking for:** definition, when it matters, how to check, what breaks it.

</details>

### 9. Your model scored well offline but performs badly in production. What could be wrong? · Intermediate

<details>
<summary>Model answer</summary>

I would investigate in this order. **Leakage** in the offline evaluation: a feature not available at prediction time, or preprocessing fitted on evaluation data, so the offline score was never real. **Training-serving skew:** features computed differently in production (different code, units, default values, or timing); deploying the whole pipeline and logging production features to compare their distributions with training data reveals it. **Split mismatch:** a random split on time-ordered data hides drift; re-evaluating with a time-based split often shows the real performance. **Drift:** the population or the relationship changed (a new market, a new product, an economic shock), which monitoring of inputs, predictions and outcomes detects. **Feedback effects:** the model's actions change the data (customers contacted no longer churn, so labels change). In a project this week, a marketing model with a ROC AUC of 0.81 on a random split dropped to 0.58 on later months, because the economic context was outside the training range.

**Looking for:** a structured checklist, leakage, skew, split, drift, monitoring.

</details>

### 10. Why should an LLM engineer know classical machine learning? · Fundamental

<details>
<summary>Model answer</summary>

Three reasons. First, many problems are better solved with a classical model: structured, tabular predictions (churn, fraud, pricing, routing) are faster, cheaper, more accurate and easier to explain with gradient boosting than with an LLM, which costs money per call and adds latency. Second, LLM systems contain classical components: classifiers that route requests, rerankers, embedding-based similarity, anomaly detection, and models trained on LLM-generated features. Third, and most important, **evaluation** is the same discipline: held-out sets, no leakage between prompts and test examples, metrics chosen from the use case, paired comparisons on the same examples, and suspicion toward results that are too good. An engineer who can evaluate a classifier honestly will evaluate RAG pipelines and agents honestly.

**Looking for:** the right tool for the job, hybrid systems, and evaluation as the shared skill.

</details>

### 11. How would you explain a model's predictions to a business team? · Intermediate

<details>
<summary>Model answer</summary>

Globally, I show which features the model relies on with **permutation importance** on held-out data (impurity-based importance is biased toward continuous and high-cardinality features), grouping correlated features, because they share importance. To show the direction and shape of effects, partial dependence plots; for a single prediction, SHAP values or, for a linear model, the coefficients as odds ratios on standardized features. A shallow decision tree trained on the model's outputs or on clusters can give simple rules. Most important is the warning: these tools explain the **model**, not the world. A feature that matters is associated with the outcome, not necessarily a cause you can act on: customers who open many support tickets churn more, but making support harder to reach will not keep them.

**Looking for:** permutation importance on held-out data, correlation caveat, local versus global explanations, causality warning.

</details>

### 12. How would you compare two models fairly? · Advanced

<details>
<summary>Model answer</summary>

Fix the protocol before training: the metric (from the use case), the splitter, and a test set that is used once. Evaluate both models with the **same folds**, so that differences in fold difficulty cancel out, and look at the per-fold differences: a model that wins in every fold is more convincing than a gap between two means that is smaller than their standard deviations. Use repeated cross-validation if the differences are small. If one model was tuned, its best cross-validation score is optimistically biased (it is the maximum of many noisy estimates); nested cross-validation or the final test set gives an unbiased estimate. Then go beyond the score: performance on important segments, calibration, robustness on a time-based split, inference cost, interpretability and maintenance. With equal performance, choose the simpler model.

**Looking for:** paired comparisons, winner's curse and nested cross-validation, criteria beyond the score.

</details>

### 13. Design a churn prediction system for a SaaS company · Advanced

<details>
<summary>Model answer</summary>

**Framing:** define churn precisely (cancellation within 90 days of a reference date), who uses the predictions (the customer success team, with a fixed capacity of calls per week) and the metric (precision at k, profit at the chosen threshold). **Data:** build a snapshot per customer and reference date with features computed only from data before that date (usage, adoption, support, billing, tenure), review the availability of every column, and label with outcomes after the date. **Evaluation:** train on older reference dates and validate and test on the most recent ones; compare a baseline, logistic regression and gradient boosting in pipelines; tune the threshold on validation data; check calibration if risks are shown as probabilities. **Deployment:** a batch job that scores customers weekly with the saved pipeline, writes scores and top reasons to the CRM, and logs features and predictions. **Monitoring:** input drift, score distribution, and realized churn of contacted versus not contacted customers; an A/B holdout to measure the real effect of the calls, because the model's actions change the outcomes it predicts. **Retraining** on a schedule, with the same time-based evaluation.

**Looking for:** label and feature timing, time-based evaluation, business metric, deployment as a pipeline, monitoring and the feedback loop.

</details>
