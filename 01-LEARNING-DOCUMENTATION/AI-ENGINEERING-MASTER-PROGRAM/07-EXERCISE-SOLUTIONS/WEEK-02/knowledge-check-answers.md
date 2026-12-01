# Week 2 Knowledge Check Answers

Answer each question from memory first, out loud or in writing, then compare. If your answer misses the key idea, re-read the lesson section before moving on.

---

## Lesson 2.1: The Machine Learning Workflow

**KC 2.1.1** Because everything you learn from data can influence your decisions, even informally. If you look at the whole dataset while choosing features, transformations or models, some of the test set's particularities shape those choices, and the final test score becomes optimistic. Separating it first guarantees that the test set answers one question at the end: how does the complete procedure perform on data that played no role in building it?

**KC 2.1.2** `DummyRegressor(strategy="mean")` predicts the training mean for every row. R squared is defined as 1 minus (sum of squared errors of the model) / (sum of squared errors of predicting the mean). On the training data the two sums are identical, so R squared is exactly 0. On other data, the training mean is not exactly the mean of that data, so R squared is slightly different from 0 (it was -0.000 on the test set).

**KC 2.1.3** Least squares finds the best linear combination of the features. Standardizing a feature only multiplies it by a constant and shifts it; the model compensates exactly by dividing its coefficient by the same constant and adjusting the intercept, so the predictions are identical. The coefficients change because they are now expressed per standard deviation instead of per original unit, which makes them comparable with each other. This invariance holds for plain least squares only; regularized models (Lesson 2.2) and distance-based models do depend on the scale.

**KC 2.1.4** Gradient boosting is flexible: it fits the training data much more closely than it generalizes (training R squared 0.880, test 0.835), a sign of some variance, though its test score is still by far the best. Linear regression has limited capacity: it cannot fit the non-linear patterns even on its training data, so training and test scores are similar (0.613 and 0.576). Its error is mostly bias. A gap between training and test scores is not a problem by itself; what matters is the test score and whether the gap can be reduced without losing it.

**KC 2.1.5** First, load model files only from **trusted** sources: loading a joblib or pickle file can execute arbitrary code. Second, load them with **compatible library versions**: a model saved with one scikit-learn version may fail or behave differently with another, so record the versions (the `uv.lock` file does) and save them with the model. (Lesson 2.6 adds a third: custom functions used in a pipeline are saved by reference, so they must live in an importable module.)

## Lesson 2.2: Regression

**KC 2.2.1** The model is **biased**: it systematically pulls predictions toward the average, overestimating cheap districts and underestimating expensive ones. A linear function of these features cannot represent the true relationship (non-linear effects, interactions between location and income), and the capped target adds to the problem at the top. Residuals that depend on the true value (or on any feature) show that something is missing from the model; good residuals look like random noise around zero.

**KC 2.2.2** Polynomial features multiply features together and raise them to powers. A few districts have extreme values (average occupancy over 500, very large populations); cubed or multiplied, these become astronomically large, and the least-squares solution places huge coefficients on them. When such a district falls in a validation fold, the prediction explodes (RMSE above 800 in one fold). The logarithm (`log1p`) compresses the long tails before the expansion, so no single district dominates, and degree 2 became stable and better than linear (0.620 against 0.720).

**KC 2.2.3** On the left, with a small `alpha`, the penalty is weak: the model keeps the instability of the many polynomial coefficients, with a reasonable mean but bad folds (high variance). On the right, with a very large `alpha`, the coefficients are squeezed toward zero, the model becomes too simple and the error rises again (high bias). In between, the curve reaches its minimum: the best balance. This shape is the bias-variance trade-off measured on real data.

**KC 2.2.4** The L1 penalty adds the sum of the absolute values of the coefficients. Its cost grows at the same rate however small a coefficient is, so for weak features the optimum is exactly zero rather than a small value: the feature is removed. Care is needed because, when features are correlated, Lasso keeps one of them somewhat arbitrarily and drops the others; on a different sample it may keep another one. The selected list is a property of the model on this sample, not proof that the dropped features are irrelevant.

**KC 2.2.5** Any two of: every coefficient can be explained to stakeholders or regulators; it deploys anywhere without a tree library and predicts in microseconds on tiny devices; it extrapolates smoothly instead of stopping at the edge of the training range; it is more stable when retrained on new data; it is simpler to maintain and to monitor. The right choice depends on these constraints as much as on the score.

## Lesson 2.3: Classification

**KC 2.3.1** Accuracy uses the default threshold of 0.5. Churn is rare (13.5%), so the model's probabilities rarely exceed 0.5: it flags very few customers, and its accuracy stays close to the "nobody churns" baseline (0.868 against 0.865). ROC AUC ignores the threshold: it measures whether churners get higher scores than non-churners, and they do much more often than not (0.775). The ranking is useful; the 0.5 threshold is the problem.

**KC 2.3.2** Because a missed churner costs far more (500 euros of lost value) than an unnecessary call (5 euros). With a call that saves one at-risk customer in five, calling is worth it as soon as the churn probability exceeds `5 / (0.2 * 500) = 0.05`. Lowering the threshold flags many customers who will not churn, but each one costs only 5 euros, while each additional churner found brings 100 euros of expected value.

**KC 2.3.3** The odds of churn are multiplied by 0.5, that is, halved, when the feature increases by one standard deviation, with all other features held constant. It is a protective factor. (Odds are p / (1 - p), not the probability itself; for rare events the two behave similarly.)

**KC 2.3.4** A perfect training score means that the tree has grown until every leaf is pure: it has memorized the training customers, including their noise. Its test AUC was much lower (0.648) than a depth-4 tree's (0.749). A training score is not evidence of quality; a large gap between training and test scores is the signature of overfitting.

**KC 2.3.5** ROC AUC depends only on the **order** of the scores: it is the probability that a random positive gets a higher score than a random negative. Any score that ranks examples in the same order gives the same AUC, whether it is a probability, a log-odds or a signed distance to the SVM's boundary. Probabilities are needed only to interpret the score as a risk or to apply cost-based thresholds.

## Lesson 2.4: Ensembles

**KC 2.4.1** In a random forest, each tree is trained independently and the predictions are **averaged**: more trees only reduce the variance of the average and converge to a limit, so they cost time but do not add overfitting. In boosting, each new tree is **fitted to the errors** of the current ensemble: after the real patterns are learned, further trees start fitting the noise of the training data, so the training error keeps falling while the validation error rises.

**KC 2.4.2** Early stopping needs validation data that the trees are not trained on (here, 15% of the training data set aside with `validation_fraction`), a score to monitor (the loss by default) and a patience (`n_iter_no_change`). `n_iter_` is the number of boosting iterations actually performed before training stopped. In scikit-learn, the model keeps all of these trees, including the last few added after the best validation score (Exercise 2.4.2).

**KC 2.4.3** Compare the difference between their mean cross-validated scores with the spread of the scores across folds (the standard deviation). A difference smaller than the spread is not conclusive; a difference several times larger is probably real. Lesson 2.7 adds a stronger tool: compare the models fold by fold on the same folds, and check whether one wins consistently.

**KC 2.4.4** Impurity-based importance is computed on the **training** data and rewards every split that reduces impurity. A continuous random column offers thousands of possible split points, and deep trees use some of them to fit noise in the training data, so its impurity decrease adds up. On new data those splits are useless, which permutation importance on held-out data reveals (about zero).

**KC 2.4.5** On the training data, the model has partly memorized the noise, so shuffling a feature it overfitted on hurts the training score even though the feature does not help on new data. Permutation importance on held-out data measures how much each feature contributes to **generalization**, which is the question that matters.

## Lesson 2.5: Clustering

**KC 2.5.1** The goal was to describe **behavior**, so the segments were built from usage and support features only. Including churn would have made the clusters partly a churn split, and the segments' churn rates would then prove nothing. Instead, churn was used afterwards as an **independent check**: clusters built without it showed churn rates from 7% to 24%, evidence that they capture real differences.

**KC 2.5.2** Inertia (the sum of squared distances to the nearest centroid) always decreases when `k` grows, because more centroids are always closer to the points; with one cluster per customer, it reaches zero. Its minimum is therefore meaningless. You look instead for the elbow, combine it with the silhouette score, and above all with the usefulness of the segments.

**KC 2.5.3** That clusters exist but overlap: customers do not form well-separated groups; behavior is a continuum, and many customers sit between two segments. This is typical of real behavioral data. The segments are a useful simplification for action, not a natural truth, and borderline customers can move between segments easily.

**KC 2.5.4** Loadings are the weights of the original features in each principal component, so they tell you what each axis means (here, a "size" axis dominated by seats and fee and an "engagement" axis dominated by logins, features and recency). A 2-D plot can be misleading because it keeps only part of the variance (about 72% here): clusters that overlap in the projection may be separated in the full space, and points that look close may be far apart.

**KC 2.5.5** Run K-Means again with different random seeds and compare the labels with the adjusted Rand index (sensitivity to initialization), and fit on random subsets of the customers (for example each half) and compare the assignments of the same customers (sensitivity to the data). High ARI values in both tests mean the segments are robust.

## Lesson 2.6: Features and Pipelines

**KC 2.6.1** Logistic regression computes a weighted sum of its inputs: it cannot create thresholds ("fewer than 2 logins per user") or interactions ("new **and** not onboarded") by itself, so engineered features give it information it could not reach (0.757 to 0.791). Gradient boosting builds thresholds and interactions with its trees, so most of that information was already accessible to it (0.790 to 0.797, within the noise).

**KC 2.6.2** Review every column's availability with someone who knows the business process: "when is this value known, compared with the moment of prediction?" Look at the importance of each feature and at single-feature models: one feature that gives most of the score is a suspect. Be suspicious of scores that are much better than expected or than published results. Check the code for preprocessing outside the pipeline and for splits that mix time periods or groups. Finally, evaluate on the most recent data with a time split.

**KC 2.6.3** (1) The data had 2,000 columns of random numbers and no signal. (2) `SelectKBest` computed, on **all** training rows including those later used for validation, the correlation of each column with churn, and kept the 20 strongest. (3) Among 2,000 random columns, some are correlated with churn in these specific rows by pure chance. (4) Cross-validation then trained and validated on these 20 columns; the validation rows had helped choose them, so their chance correlations were real for those rows. (5) The model "predicted" those coincidences, giving 0.653 instead of the honest 0.519 obtained with the selection inside the pipeline.

**KC 2.6.4** The `OneHotEncoder` has `handle_unknown="ignore"`: all the one-hot columns of `country` are zero for this customer, as if the country were unknown, and the model predicts from the other features. Without that option, the pipeline would raise an error in production the day the first customer from a new country signs up.

**KC 2.6.5** Training-serving skew is a difference between how features are computed during training and in production (different code, a different imputation value, a different unit or category list), which silently degrades predictions. Saving the whole fitted pipeline (feature function, imputation values, scaling statistics, category lists and model) and calling it on raw data in production means there is only one implementation of the preprocessing, so the two cannot diverge.

## Lesson 2.7: Evaluation and Model Selection

**KC 2.7.1** The gap between training and validation scores, which is the diagnosis. Logistic regression scored almost the same on both (0.805 and 0.791 ROC AUC): it does not overfit, so its limit is capacity or features. Gradient boosting scored 0.931 on training folds against 0.797 on validation folds: it overfits, so regularization might help, which the random search confirmed.

**KC 2.7.2** Some folds are harder than others for every model. Two means with standard deviations mix that shared fold difficulty with the real difference between models, so the spreads overlap even when one model is genuinely better. Comparing fold by fold cancels the shared part: when tuned boosting beat logistic regression in all five folds, that consistency was strong evidence, although the difference of means (0.016) was smaller than one standard deviation.

**KC 2.7.3** The best score is the maximum of many noisy estimates computed on the same folds: the winning configuration was chosen partly because it happened to do well on those folds, so its score is biased upward (the winner's curse). An unbiased estimate needs data that played no role in the selection: the final test set, or nested cross-validation, where the whole search runs inside each outer fold and is scored on the outer validation fold (Exercise 2.7.3: 0.796 nested against a best score of 0.800).

**KC 2.7.4** A small, stable gap with low scores means **underfitting** (high bias). Try more capacity or better information: new or engineered features (as the `low_usage` flag of Exercise 2.6.1 showed), a more flexible model, weaker regularization. Do not spend time collecting more data of the same kind (the curve is flat) or on stronger regularization (it would increase the bias).

**KC 2.7.5** Class weights distort the probabilities: in Lesson 2.7, the balanced model predicted an average churn probability of 0.40 for an actual rate of 0.135, so a revenue-at-risk forecast would be about three times too high, even though the ranking (ROC AUC) is almost the same. Show it by comparing the mean predicted probability with the actual churn rate on out-of-fold predictions, with a calibration curve, and with the Brier score. Fix: train without class weights, or recalibrate the probabilities (`CalibratedClassifierCV`) on held-out data, and re-tune any threshold.
