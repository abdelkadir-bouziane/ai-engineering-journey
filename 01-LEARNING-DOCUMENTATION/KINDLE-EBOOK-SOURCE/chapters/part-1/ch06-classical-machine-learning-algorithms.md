# Chapter 6: Classical Machine Learning Algorithms

This chapter explains how the main classical algorithms work: linear and logistic regression, regularized linear models, decision trees, random forests, gradient boosting, support vector machines, k-nearest neighbors, K-Means clustering and principal component analysis. For each one, you will see the idea, how it learns, what its hyperparameters control, when it works well, and how it fails.

You will not implement these algorithms from scratch in production; scikit-learn and specialized libraries do it far better. But understanding how they work is what lets you choose the right one, prepare the data it needs, tune it sensibly, interpret its output and debug it when results look wrong. It is also the vocabulary of every machine learning interview.

## 6.1 Linear Regression

### The model

**Linear regression** predicts a number as a weighted sum of the features plus a constant:

```text
y_hat = w_1*x_1 + w_2*x_2 + ... + w_n*x_n + b
```

The weights `w` (also called **coefficients**) and the **intercept** `b` are the parameters. With the vector notation of Chapter 4, the prediction is `dot(w, x) + b`, and for a whole dataset, `X @ w + b`. Geometrically, with one feature the model is a straight line; with two, a plane; with more, a "hyperplane".

### How it learns

The standard loss is the **mean squared error (MSE)**: the average of the squared differences between predictions and true values. Squaring makes all errors positive and punishes large errors more than small ones. Training finds the weights that minimize it, a method called **ordinary least squares**.

Linear regression is one of the rare models with an exact solution: a formula from linear algebra gives the optimal weights directly. For very large datasets, gradient descent (Chapter 4) is used instead, and the loss surface is a convex bowl, so it reaches the same answer.

### Interpreting the coefficients

Each coefficient says how much the prediction changes when its feature increases by one unit, **with all other features held constant**. In a model of house prices, a coefficient of 0.4 on "median income (in tens of thousands of dollars)" means that, other things equal, each additional ten thousand dollars of median income is associated with a 0.4 unit increase of the predicted value.

Three cautions apply. First, coefficients depend on the units of the features: to compare their importance, standardize the features first (Chapter 7). Second, when features are strongly correlated with each other (**multicollinearity**), individual coefficients become unstable and hard to interpret, even if predictions remain good. Third, a coefficient describes an association in the data, not a causal effect (Chapter 4).

### Strengths and limits

Linear regression is fast, stable, and transparent. It works well when the relationship between features and target is roughly linear and additive. It fails when the relationship is curved or when features interact (the effect of one depends on another). You can extend it by adding transformed features, such as squares of features or products of pairs of features (**polynomial features**), or the logarithm of a skewed feature. Doing so increases capacity, and with it the risk of overfitting, which leads to regularization.

## 6.2 Regularized Linear Models: Ridge, Lasso and Elastic Net

Regularization (Chapter 5) adds a penalty on the size of the coefficients to the loss.

**Ridge regression** uses an **L2 penalty**: the sum of the squared coefficients, multiplied by a strength called `alpha` in scikit-learn. All coefficients shrink toward zero, large ones more than small ones, which makes the model less sensitive to noise and to correlated features. Coefficients become small but rarely exactly zero.

**Lasso regression** uses an **L1 penalty**: the sum of the absolute values of the coefficients. Its special property is that it sets some coefficients **exactly to zero**, removing the corresponding features from the model. Lasso therefore performs **feature selection**, useful when you suspect that many features are irrelevant.

**Elastic Net** combines both penalties, with a mixing parameter between them. It keeps Lasso's sparsity while behaving better than Lasso when features are correlated.

| Model | Penalty | Effect on coefficients | Use when |
|---|---|---|---|
| Linear regression | None | Unconstrained | Few features, plenty of data |
| Ridge | L2 | All shrink smoothly | Many correlated features |
| Lasso | L1 | Some become exactly zero | You expect many useless features |
| Elastic Net | L1 + L2 | Sparse and stable | Many features, some correlated |

Two practical rules follow. The penalty strength is a hyperparameter chosen by validation: too weak and the model overfits; too strong and it underfits, with all coefficients squeezed toward zero. And **features must be scaled** before regularization, because the penalty treats all coefficients equally: a feature measured in large units naturally has a small coefficient and would escape the penalty.

## 6.3 Logistic Regression

### From scores to probabilities

Despite its name, **logistic regression** is a classification model. It computes a linear score exactly like linear regression, then passes it through the sigmoid function (Chapter 4) to obtain a probability between 0 and 1:

```text
score = dot(w, x) + b
p     = sigmoid(score) = 1 / (1 + exp(-score))
```

A score of 0 gives a probability of 0.5. The set of points where the score is exactly 0 is the **decision boundary**, and for logistic regression it is a straight line (or a hyperplane): one side is predicted positive, the other negative, at the default threshold of 0.5.

### How it learns

Logistic regression is trained by minimizing the **log loss** (cross-entropy) of Chapter 4, which corresponds to maximum likelihood. There is no exact formula, but the loss is convex, so gradient-based solvers reliably find the optimum.

### Interpreting coefficients: log-odds and odds ratios

The **odds** of an event are its probability divided by the probability of its opposite: a probability of 0.8 means odds of 4 to 1. The score of logistic regression is the **logarithm of the odds**, so each coefficient tells you how much the log-odds change when a feature increases by one unit. Taking the exponential of a coefficient gives an **odds ratio**: a coefficient of 0.69 means that the odds roughly double (exp(0.69) is about 2) for each additional unit of the feature. Odds ratios are standard in medicine and finance, and a reason logistic regression remains popular where explanations are required.

### Regularization in practice

In scikit-learn, logistic regression is regularized by default with an L2 penalty. Its strength is controlled by the parameter `C`, which is the **inverse** of the regularization strength: a small `C` means strong regularization, a large `C` means weak regularization. This inversion is a common source of confusion, so check the direction each time.

> **Note:** since scikit-learn 1.8, the type of penalty of `LogisticRegression` is chosen with the `l1_ratio` parameter (0 for L2, 1 for L1, in between for Elastic Net) and the strength with `C` (with `C` set to infinity for no penalty). The older `penalty` parameter is deprecated. Many tutorials still use it.

### Multiple classes

For more than two classes, logistic regression computes one score per class and turns the scores into probabilities with the **softmax** function (Chapter 4). This version is called **multinomial logistic regression**, and it is the same structure as the final layer of most neural network classifiers, including language models choosing their next token.

## 6.4 Decision Trees

### The idea

A **decision tree** predicts by asking a sequence of yes/no questions about the features, like a game of twenty questions. Each internal **node** tests one feature against a threshold ("Is the number of logins in the last 30 days below 5?"), each branch follows an answer, and each **leaf** gives a prediction: the majority class of the training examples that reached it (classification), or their average target (regression).

```text
            logins_30d < 5 ?
             /            \
           yes             no
           /                 \
   tenure < 6 months?     payment_failures > 1?
     /        \              /          \
  churn 70%  churn 30%   churn 45%   churn 5%
```

### How a tree is grown

Trees are built greedily, from the top down. At each node, the algorithm tries every feature and many thresholds, and chooses the split that makes the two resulting groups as **pure** as possible, meaning each group is dominated by one class. Purity is measured by an **impurity** function: **Gini impurity** or **entropy** for classification, variance (squared error) for regression. The process repeats in each child node until a stopping rule applies.

### A split, computed

Consider 1,000 customers, 100 of whom churned (10%). The **Gini impurity** of a group is 1 minus the sum of the squared class proportions: for this group, 1 - (0.1^2 + 0.9^2) = 0.18. A pure group has impurity 0; a 50/50 group has the maximum, 0.5.

Suppose the question "logins in the last 30 days below 5?" sends 200 customers left, 70 of whom churned (35%), and 800 right, 30 of whom churned (3.75%):

```text
 left  (200): 1 - (0.35^2 + 0.65^2)     = 0.455
 right (800): 1 - (0.0375^2 + 0.9625^2) = 0.072
 weighted:    0.2 * 0.455 + 0.8 * 0.072 = 0.149
```

The weighted impurity after the split (0.149) is lower than before (0.18), so the split is useful, even though the left group alone is *more* mixed than the parent. What matters is that the split separates customers into a small, high-risk group and a large, very low-risk group. The tree compares this reduction with that of every other candidate question and keeps the best one.

### Controlling complexity

An unrestricted tree keeps splitting until every leaf is pure, which usually means memorizing the training data: massive overfitting. The main hyperparameters limit growth: **maximum depth**, **minimum number of examples per leaf**, **minimum number of examples to split a node**, and **maximum number of leaves**. Pruning after growth is another option.

### Strengths and weaknesses

Trees have attractive properties. They handle numerical and categorical features, need **no feature scaling** (a threshold question does not care about units), capture **non-linear relationships** and **interactions** naturally (the question asked in a branch depends on earlier answers), and small trees are easy to explain.

Their weaknesses are serious, though. A single deep tree has **high variance**: a small change in the training data can produce a completely different tree. Its decision boundaries are made of axis-aligned steps, so it approximates smooth or diagonal relationships clumsily. And its predictions are piecewise constant: a regression tree cannot predict values outside the range seen in training. These weaknesses are exactly what ensembles fix.

## 6.5 Ensembles and Random Forests

### The wisdom of crowds

An **ensemble** combines the predictions of many models. If the models make errors that are at least partly independent, averaging them cancels much of the error. This is the statistical version of the wisdom of crowds: the average guess of many people is often better than most individual guesses.

### Bagging

**Bagging** (bootstrap aggregating) trains many copies of the same model on different **bootstrap samples** of the training data: random samples of the same size, drawn with replacement, so each sample contains some examples several times and leaves others out. The final prediction is the average (regression) or the majority vote (classification). Bagging reduces variance strongly, which makes it a perfect match for deep trees: low bias, high variance.

### Random forests

A **random forest**, introduced by Leo Breiman in 2001, is bagging of decision trees with one more source of randomness: at each split, only a random subset of the features is considered. This forces trees to differ from each other even when one feature is very strong, which makes their errors more independent and the average better.

Random forests are robust and need little tuning: the number of trees (more is better, until the gain becomes negligible), the number of features tried at each split, and the depth or leaf-size limits. They rarely overfit badly as trees are added. A bonus: because each tree leaves out about a third of the examples, those **out-of-bag** examples give a free validation estimate.

Random forests report a **feature importance** based on how much each feature reduces impurity across all trees. It is convenient but biased toward features with many possible split points (continuous features, or categories with many levels). **Permutation importance**, explained in Chapter 7, is more reliable.

## 6.6 Gradient Boosting

### Learning from mistakes, one tree at a time

**Boosting** builds an ensemble sequentially instead of in parallel. Each new model concentrates on the errors of the ensemble built so far. **Gradient boosting**, formalized by Jerome Friedman in 2001, does this with small decision trees: each new tree is trained to predict the **residual errors** (more precisely, the negative gradient of the loss) of the current ensemble, and its prediction is added, scaled down by a **learning rate**.

```text
prediction_0 = a constant (e.g. the mean)
tree_1 learns the errors of prediction_0
prediction_1 = prediction_0 + lr * tree_1
tree_2 learns the errors of prediction_1
...
```

Each tree is a small correction. Hundreds or thousands of small corrections produce a very accurate model. Where bagging reduces variance by averaging strong learners, boosting mostly reduces **bias** by combining weak learners.

### The key hyperparameters

| Hyperparameter | Effect | Typical approach |
|---|---|---|
| Number of trees | More trees fit the training data better | Use early stopping on validation data |
| Learning rate | Size of each correction | Smaller is more accurate but needs more trees |
| Tree size (depth or leaves) | Complexity of each correction | Small trees (for example 3 to 8 levels, or 31 leaves) |
| Regularization | L2 on leaf values, minimum examples per leaf | Tune when overfitting |

The learning rate and the number of trees interact: halving the learning rate roughly doubles the number of trees needed, usually with a small gain in accuracy. **Early stopping**, which stops adding trees when the validation score stops improving, sets the number of trees automatically.

### Implementations

Gradient boosting has several excellent implementations. **XGBoost** (2016) made it famous by winning many machine learning competitions. **LightGBM** (Microsoft, 2017) introduced faster histogram-based training. **CatBoost** (Yandex) handles categorical features particularly well. scikit-learn's **HistGradientBoostingClassifier** and **HistGradientBoostingRegressor** use the same histogram technique: they first group each feature's values into at most 255 bins (plus one bin reserved for missing values), which makes training fast on large datasets. They also handle missing values natively, and can treat categorical features natively.

### Why it dominates tabular data

On typical tabular business data, well-tuned gradient boosting is very often the most accurate model, as noted in Chapter 5. It captures non-linear relationships and interactions, handles mixed feature types and missing values, needs no scaling, and trains quickly. When you have a table and a target, gradient boosting is the first serious model to try after a baseline and a linear model.

Its weaknesses: it has more hyperparameters than a random forest and can overfit if trees are too deep or too many without early stopping; it is less interpretable than a linear model; and, like all trees, it cannot extrapolate beyond the range of the training targets.

## 6.7 Support Vector Machines

### The maximum-margin idea

A **support vector machine (SVM)**, popularized by Cortes and Vapnik in 1995, is a classifier that looks for the boundary separating the two classes with the **widest possible margin**: the largest empty corridor between the closest examples of each class. The examples that touch the edges of the corridor are the **support vectors**; they alone determine the boundary. A wide margin makes the classifier robust to small variations in new data.

Real data is rarely perfectly separable, so SVMs allow some examples inside the margin or on the wrong side, with a penalty. The hyperparameter `C` controls the trade-off: a large `C` tolerates few violations (narrow margin, risk of overfitting); a small `C` tolerates more (wide margin, more regularization).

### Kernels

A linear SVM draws a straight boundary. The **kernel trick** lets SVMs draw curved boundaries without explicitly creating new features: a **kernel** function measures similarity between examples as if they had been mapped into a much higher-dimensional space, where a straight boundary is possible. The most common is the **RBF** (radial basis function) kernel, whose parameter `gamma` controls how local the similarity is: a large `gamma` makes the boundary follow individual examples closely, with a risk of overfitting.

### When to use them

SVMs were the state of the art for many tasks in the 2000s. They work well on small to medium datasets with many features, such as text classification with word counts. But kernel SVMs scale poorly: training time grows much faster than the number of examples, which makes them impractical beyond a few tens of thousands of examples. They **require feature scaling**, and they do not output probabilities natively. Today, gradient boosting usually wins on tabular data and neural networks on text and images, but SVMs remain a solid choice for small datasets and a classic interview topic.

## 6.8 k-Nearest Neighbors

**k-nearest neighbors (k-NN)** is the simplest learning algorithm: it does not train at all. To predict for a new example, it finds the `k` most similar training examples according to a distance (Chapter 4), and returns their majority class or average value.

Its behavior depends on `k`: with `k = 1` it follows the training data exactly (high variance); with large `k` it averages broadly (high bias). It needs scaled features, because distances are dominated by large-valued features. And it suffers from the **curse of dimensionality**: in spaces with many dimensions, all points tend to be far from each other and distances become less informative.

k-NN is rarely the best classifier, but the idea is central to AI engineering: **finding the nearest neighbors of a vector** is exactly what vector search does in a RAG system (Chapter 17). The difference is scale: with millions of documents, exact nearest-neighbor search is too slow, and approximate algorithms take over.

## 6.9 K-Means Clustering

### The algorithm

**K-Means** is the most widely used clustering algorithm. You choose the number of clusters `k`, and it partitions the examples into `k` groups, each represented by its **centroid** (the average of its members):

```text
1. Place k centroids (k-means++ chooses spread-out
   starting points).
2. Assign each example to its nearest centroid.
3. Move each centroid to the mean of its examples.
4. Repeat 2 and 3 until assignments stop changing.
```

The algorithm minimizes the **inertia**: the total squared distance between examples and their centroid. It always converges, but possibly to a local optimum that depends on the starting centroids, so it is run several times with different starts, keeping the best result. The **k-means++** initialization (Arthur and Vassilvitskii, 2007) chooses well-spread starting centroids and makes poor results much less likely.

### Choosing k

There is no label to tell you the right number of clusters, so you combine heuristics and judgment. The **elbow method** plots inertia against `k` and looks for the point where adding clusters stops reducing inertia much. The **silhouette score**, between -1 and 1, measures how close each example is to its own cluster compared with the nearest other cluster; higher is better. Most importantly, clusters must be **useful**: a marketing team can act on four interpretable customer segments, not on seventeen.

### Assumptions and limits

K-Means works best when clusters are roughly spherical, of similar size and similar density, because it assigns points to the nearest centroid. It struggles with elongated or nested shapes, and outliers pull centroids away. It requires scaled numerical features, since it relies on distances. Alternatives exist for other shapes: **DBSCAN** finds dense regions of any shape and labels isolated points as noise; **hierarchical clustering** builds a tree of nested clusters; **Gaussian mixture models** allow elliptical clusters and give soft assignments.

### Interpreting clusters

A cluster is only valuable once it is described: compute the average of each feature per cluster, compare with the overall average, and give each cluster a name that a business user understands ("heavy users at risk", "dormant small accounts"). Clustering results are also unstable: run it again with a different seed or slightly different data and check that the segments stay similar before building decisions on them.

## 6.10 Dimensionality Reduction with PCA

**Principal component analysis (PCA)** finds the directions in which the data varies most, and expresses each example by its coordinates along those directions, called **principal components**. The first component captures the largest share of the variance, the second the largest share of the remaining variance, at a right angle to the first, and so on. Keeping only the first few components compresses the data with minimal loss of information.

PCA is used to **visualize** high-dimensional data in two dimensions (for example, to see whether customer clusters are well separated), to **remove noise**, and to speed up other algorithms. It requires scaled features, since variance depends on units, and its components are combinations of the original features, which makes them harder to interpret. The idea of representing data in a compact space where directions carry meaning will return with embeddings in Chapter 16.

## 6.11 Choosing an Algorithm

No algorithm is best everywhere (Chapter 5), but a few rules of thumb cover most situations with tabular data.

| Algorithm | Strengths | Weaknesses |
|---|---|---|
| Linear / logistic regression | Fast, interpretable, good baseline | Misses non-linearity and interactions unless engineered |
| Decision tree | Interpretable, no scaling, non-linear | High variance, overfits alone |
| Random forest | Robust, little tuning, strong accuracy | Larger, slower, less interpretable |
| Gradient boosting | Usually the most accurate on tables | More tuning, can overfit without early stopping |
| SVM | Strong on small, wide datasets | Scales poorly, needs scaling |
| k-NN | No training, simple idea | Slow predictions, sensitive to scale and dimensions |
| K-Means | Simple, fast clustering | Needs k; assumes round, similar clusters |

A good default sequence for a new tabular problem is: a trivial baseline, then a regularized linear model (fast, interpretable, and a strong check of your features and pipeline), then gradient boosting. Compare them with the same cross-validation (Chapter 7). If the linear model is almost as good, its simplicity may be worth more than the last percentage points. If gradient boosting is much better, the relationships are non-linear or involve interactions, and your error analysis should look for them.

## Key Takeaways

- Linear regression predicts a weighted sum of features, trained by least squares; coefficients describe associations with other features held constant, and depend on units.
- Ridge (L2) shrinks all coefficients, Lasso (L1) sets some to zero and selects features, Elastic Net combines them; scale features before regularizing.
- Logistic regression passes a linear score through a sigmoid, is trained with log loss, and its coefficients are log-odds; in scikit-learn, `C` is the inverse of regularization strength, and since version 1.8 `l1_ratio` replaces the deprecated `penalty` parameter.
- Decision trees split greedily on the purest questions, need no scaling and capture interactions, but a single deep tree overfits and is unstable.
- Random forests average many decorrelated trees trained on bootstrap samples, reducing variance with little tuning.
- Gradient boosting adds many small trees, each correcting the current errors, scaled by a learning rate; with early stopping, it is usually the strongest model for tabular data.
- SVMs maximize the margin and use kernels for curved boundaries, but scale poorly and need scaled features; k-NN predicts from the nearest examples, the same idea as vector search.
- K-Means partitions data around centroids; choose k with the elbow, the silhouette score and usefulness; scale features; interpret and check the stability of clusters.
- PCA compresses data into the directions of largest variance, mainly for visualization and noise reduction.
- Start with a baseline, then a regularized linear model, then gradient boosting, all compared with the same validation procedure.
