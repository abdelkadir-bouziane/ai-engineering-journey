# Glossary

Definitions of the technical terms used in the program. This file is generated from
`KINDLE-EBOOK-SOURCE/references/glossary.toml`, the same source as the ebook glossary;
edit the source, not this file. The number in brackets is the ebook chapter that explains the term.

## A

**Accuracy**: The share of correct predictions; misleading on imbalanced data. [7]

**Agent**: In LLM applications, a system in which a model decides which actions to take, such as which tools to call, in a loop until a task is complete. In reinforcement learning, the learner that takes actions in an environment to obtain rewards. [21]

**Aggregation**: An operation that reduces many values to fewer values, such as a sum, a mean or a maximum, often along one axis or per group. [3]

**AI engineering**: The discipline of building reliable products on top of foundation models, using prompting, retrieval, tools, fine-tuning, evaluation and production engineering practices. [1]

**AI winter**: A period of reduced funding and interest in AI that followed promises the technology could not yet keep. [1]

**Anomaly detection**: Finding examples that are unusual compared with the rest, such as fraud or failing machines. [5]

**Apache Arrow**: A standard in-memory columnar data format used to exchange data efficiently between tools. [3]

**Application (Python project)**: A Python project that is run, such as a service, a command-line tool or a pipeline. Applications may pin exact dependency versions. [2]

**Artificial intelligence (AI)**: The broad field of computer systems that perform tasks usually associated with human intelligence, such as understanding language, recognizing images, making decisions or learning from experience. [1]

**Asyncio**: Python's framework for asynchronous programming, in which one thread runs many coroutines concurrently by switching between them while they wait for I/O. [2]

**Attention**: A mechanism that lets each element of a sequence build its representation from a weighted combination of other elements, where the weights reflect relevance. The core of the transformer. [11]

**Average precision (PR AUC)**: The summary of the precision-recall curve; more informative than ROC AUC when positives are rare. [7]

**Axis**: One dimension of an array. The number of axes is the array's rank; aggregations collapse the axis they are given. (In Matplotlib, axes also means an individual plot inside a figure.) [3]

## B

**Backpropagation**: The algorithm that computes the gradient of the loss with respect to every parameter of a neural network, by applying the chain rule from the loss back through each layer. [8]

**Bagging**: Bootstrap aggregating: training copies of a model on bootstrap samples and averaging their predictions to reduce variance. [6]

**Base rate**: How common an event is in the population before any evidence is considered. Low base rates make most alerts of even accurate detectors false. [4]

**Baseline**: The simplest reasonable solution, such as predicting the most frequent class, used as a reference that a model must beat. [5]

**Batch**: A group of examples processed together, which is much more efficient for models than processing examples one at a time. [9]

**Bayes' theorem**: The rule that relates P(A given B) to P(B given A): P(A | B) = P(B | A) * P(A) / P(B). [4]

**Bayesian optimization**: Hyperparameter search that uses previous results to choose the next configurations to try. [7]

**Bernoulli distribution**: The distribution of a single yes/no event that is yes with probability p. [4]

**Bias (statistical)**: The part of a model's error caused by wrong assumptions in its model family; high bias means underfitting. [5]

**Binary classification**: Classification with two classes, such as churn or not. [5]

**Boolean mask**: An array of true and false values used to select the elements or rows that satisfy a condition. [3]

**Boosting**: Building an ensemble sequentially, each new model focusing on the errors of the previous ones. [6]

**Bootstrap sample**: A random sample of the same size as the dataset, drawn with replacement. [6]

**Broadcasting**: NumPy's rules for combining arrays of different shapes by virtually stretching axes of size 1, without copying data. [3]

**Build backend**: The tool declared in pyproject.toml that turns a project into an installable package. [2]

## C

**Calibration**: The agreement between predicted probabilities and observed frequencies. [7]

**Capacity**: The ability of a model family to represent complicated functions; more capacity means more risk of overfitting. [5]

**CatBoost**: A gradient boosting library known for its handling of categorical features. [6]

**Categorical distribution**: A distribution over several mutually exclusive outcomes whose probabilities sum to 1; the output of multiclass classifiers and language models. [4]

**Centroid**: The average of the examples in a cluster; K-Means represents each cluster by its centroid. [6]

**Chain rule**: The rule that the derivative of a composition of functions is the product of the derivatives along the chain; the basis of backpropagation. [4]

**Chained assignment**: Assigning through two successive selections, such as `df["a"][mask] = 0`. In pandas 3 it never modifies the original DataFrame; use a single `loc` assignment instead. [3]

**Class weights**: Weights that make errors on rare classes count more in the loss. [7]

**Classical machine learning**: Machine learning methods other than deep learning, such as linear models, decision trees and ensembles of trees, typically used on structured, tabular data. [6]

**Classification**: Supervised learning that predicts a category. [5]

**Clustering**: Grouping similar examples without labels. [5]

**Coefficient**: The weight of a feature in a linear model: the change in prediction (or log-odds) per unit of the feature, other features held constant. [6]

**Coefficient of determination (R squared)**: A regression metric comparing a model's squared error with that of always predicting the mean: 1 is perfect, 0 is no better than the mean. [7]

**Columnar**: Describes data stored column by column, which makes operations on whole columns fast. [3]

**conda**: An environment and package manager that can install Python and non-Python packages, such as compiled numerical libraries. [2]

**Conditional probability**: The probability of an event given that another event happened, written P(A | B). [4]

**Confidence interval**: A range that expresses the uncertainty of an estimate from a sample; an approximate 95% interval for a mean is the mean plus or minus about two standard errors. [4]

**Confusion matrix**: The table of true positives, false positives, false negatives and true negatives of a classifier. [7]

**Context manager**: An object used with the `with` statement that sets up a resource or a state and guarantees that it is cleaned up afterwards. [2]

**Continuous random variable**: A random variable that can take any value in a range, described by a probability density. [4]

**Convex function**: A function shaped like a single bowl, with one global minimum that gradient descent reliably reaches. Neural network losses are non-convex. [4]

**Copy (array)**: An array or DataFrame that owns its own data, so that modifying it never affects the original. [3]

**Copy-on-write**: A strategy in which derived objects share data until one of them is modified, at which point a copy is made. Always enabled in pandas 3. [3]

**Coroutine**: A function defined with `async def`, whose execution can pause at each `await` and resume later, managed by an event loop. [2]

**Correlation**: A number from -1 to 1 measuring how strongly two variables move together. Correlation does not imply causation. [4]

**Cosine similarity**: The dot product of two vectors divided by the product of their lengths: 1 for the same direction, 0 for unrelated, -1 for opposite. The main similarity measure for embeddings. [16]

**CPU-bound**: Describes work whose speed is limited by computation, such as numerical processing. [2]

**CPython**: The standard implementation of Python, written in C, which compiles code to bytecode and executes it in an interpreter. [2]

**Cross-validation**: Estimating performance by training and validating several times on different splits of the training data, and averaging the scores. [7]

**Curse of dimensionality**: The tendency of distances to become less informative as the number of dimensions grows. [6]

## D

**Data cleaning**: Turning raw data into a trustworthy dataset: fixing types and formats, handling missing values, duplicates and outliers, and validating the result. Also called preprocessing. [3]

**Data leakage**: Information from the test data, or from the future, entering the training process, which makes a model look better than it really is. [7]

**Data matrix**: The table of features used by a model, usually called X: one row per example and one column per feature. [4]

**Dataclass**: A Python class whose constructor, representation and comparison methods are generated from its declared fields. Dataclasses do not validate data. [2]

**DataFrame**: The main pandas data structure: a table with named columns, each with its own type, and an index of row labels. [3]

**DBSCAN**: A clustering algorithm that finds dense regions of any shape and labels isolated points as noise. [6]

**Decision boundary**: The surface that separates the regions where a classifier predicts different classes. [6]

**Decision tree**: A model that predicts through a sequence of yes/no questions on features, ending in leaves that give predictions. [6]

**Decorator**: A function that wraps another function to add behavior, applied with the `@` syntax. Used for retries, caching, timing, routing and tool registration. [2]

**Deep learning**: Machine learning with neural networks of many layers, which learn useful representations directly from raw data such as pixels, sound or text. [8]

**Dependency conflict**: A situation in which two packages require incompatible versions of the same dependency. [2]

**Derivative**: The slope of a function at a point: how much the output changes for a tiny change in the input. It is zero at a minimum. [4]

**Deterministic**: Describes a system that always produces the same output for the same input. [1]

**Dimension (of a vector)**: The number of elements of a vector, or the number of axes of a space. [4]

**Dimensionality reduction**: Compressing many features into a few while keeping most of the information. [5]

**Discrete random variable**: A random variable that takes separate values, each with a probability. [4]

**Distance**: The length of the difference between two vectors; small distances mean similar examples. [4]

**Distribution shift**: A difference between the distribution of the training data and the data seen in production. [5]

**Dot product**: The sum of the element-wise products of two vectors; both a weighted sum and a measure of alignment. [4]

**Drift**: A change over time in the data a system receives, or in the relationship between inputs and correct outputs, that degrades quality without any code change. [36]

**Dropout**: A regularization technique for neural networks that randomly disables some units during training. [9]

**dtype**: The data type of the elements of an array or column, such as float32, int64, str or category. [3]

**DuckDB**: An embedded analytical database that runs fast SQL queries directly on files such as CSV and Parquet, and on DataFrames. [3]

## E

**Early stopping**: Stopping training when the validation score stops improving, to avoid overfitting. [5]

**Elastic Net**: A linear model regularized with a mix of L1 and L2 penalties. [6]

**Elbow method**: Choosing the number of clusters where adding clusters stops reducing inertia much. [6]

**Embedding model**: A model that converts text, or other data, into a vector of numbers that represents its meaning, so that similar meanings get similar vectors. [16]

**Encoding (categorical)**: Turning categorical values into numbers a model can use, for example with one-hot or ordinal encoding. [7]

**Ensemble**: A combination of the predictions of several models, usually more accurate than any single one. [6]

**Entropy**: A measure of disorder used as an impurity criterion for splits in decision trees. [6]

**Environment variable**: A named value provided to a process by its environment. The standard place for configuration and secrets that change between deployments. [2]

**Epoch**: One complete pass over the training set during training. [9]

**Error analysis**: Studying the examples a model gets wrong, often grouped by segment, to find what to improve. [7]

**Evaluation**: The systematic measurement of the quality of an AI system on a representative dataset, with defined metrics. It plays the role that tests play for deterministic code. [27]

**Evaluation-driven development**: The practice of improving an AI system by changing one thing at a time and measuring the effect of each change on an evaluation dataset. [1]

**Event loop**: The scheduler of asyncio, which runs coroutines and resumes each one when the operation it awaits is ready. [2]

**Example (sample, instance)**: One data point used for training or evaluation, described by features and, in supervised learning, a label. [5]

**Expected value**: The long-run average of a random variable: each value times its probability, summed. [4]

**Expert system**: An AI program, common in the 1980s, that encodes the knowledge of human experts as a large set of if-then rules. [1]

**Exploratory data analysis (EDA)**: Getting to know a dataset before modeling it: its structure, distributions, relationships, missing values and anomalies. [3]

**Exponential function**: exp(x), e raised to the power x: always positive and fast-growing; the inverse of the logarithm. [4]

## F

**F1 score**: The harmonic mean of precision and recall. [7]

**Fancy indexing**: Selecting array elements with an array or list of positions. Returns a copy. [3]

**Feature**: A measurable property of an example that is given to a model as input, such as the number of words in an email or the age of an account. [7]

**Feature engineering**: Creating features that make patterns easier to learn, using domain knowledge. [7]

**Feature importance**: A measure of how much a model relies on each feature; impurity-based importance of tree ensembles is fast but biased. [6]

**Feature scaling**: Putting numerical features on comparable ranges, for example by standardization or min-max scaling. [7]

**Feature selection**: Keeping only the most useful features; Lasso does it automatically by setting coefficients to zero. [6]

**Feedback loop**: A situation in which a deployed model changes the data it will later be trained on, for example by triggering interventions. [5]

**Figure (Matplotlib)**: The whole image in Matplotlib, which contains one or more axes (plots). [3]

**Fine-tuning**: Further training of a pretrained model on examples of a specific task, to adapt its behavior, style or format. [12]

**Fixture**: In pytest, a function that prepares data or resources for tests and is injected by name into the tests that need it. [2]

**Flat layout**: A project layout in which the package directory sits at the root of the project. [2]

**Foundation model**: A large model trained on very broad data, usually with a simple objective, that can be adapted to many different tasks. [1]

**Free-threaded Python**: A build of CPython without the global interpreter lock, experimental in Python 3.13 and officially supported but not default in 3.14. [2]

## G

**Gaussian mixture model**: A clustering model that represents data as a mix of elliptical normal distributions, with soft assignments. [6]

**Generalization**: A model's ability to perform well on new data drawn from the same distribution as its training data. [5]

**Generalization error**: The expected error of a model on new, unseen data. [5]

**Generator**: A function that produces a sequence of values lazily with `yield`, pausing between values. (Also, in NumPy, the object that produces random numbers from a seed.) [2]

**Gini impurity**: The probability of misclassifying a random example of a node if labeled at random according to the node's class mix; a split criterion for trees. [6]

**Global interpreter lock (GIL)**: A lock in CPython that allows only one thread at a time to execute Python bytecode. [2]

**Glue language**: A language used to orchestrate components written in other, faster languages. Python's role in AI. [2]

**GPU (graphics processing unit)**: A processor with thousands of simple cores that perform arithmetic in parallel; essential for training and running deep learning models efficiently. [9]

**Gradient**: The vector of all partial derivatives of a function. It points in the direction of fastest increase; its opposite, the negative gradient, points downhill. [4]

**Gradient boosting**: An ensemble method that adds small trees sequentially, each fitting the remaining errors (negative gradient of the loss), scaled by a learning rate. [6]

**Gradient descent**: The optimization method that repeatedly moves parameters a small step against the gradient of the loss. [4]

**Gradual typing**: A type system in which type hints can be added progressively and untyped code keeps working. [2]

**Grid search**: Hyperparameter search that tries every combination of listed values. [7]

**Group k-fold**: Cross-validation that keeps all examples of a group in the same fold. [7]

**Group leakage**: Leakage caused by related examples, such as the same customer, appearing in both training and test data. [7]

## H

**Hallucination**: An output of a language model that is fluent and plausible but false, or not supported by the sources the model was given. [12]

**Hidden state**: In a notebook, variables kept in the kernel's memory that no longer correspond to the visible cells, making results hard to reproduce. [2]

**Hierarchical clustering**: Clustering that builds a tree of nested clusters by repeatedly merging or splitting groups. [6]

**High-cardinality feature**: A categorical feature with very many distinct values. [7]

**HistGradientBoosting**: scikit-learn's histogram-based gradient boosting models (classifier and regressor), fast, with native support for missing values and categories. [6]

**Hyperparameter**: A setting chosen before training that controls learning, such as a learning rate, a regularization strength or a tree depth. [7]

## I

**i.i.d. assumption**: The assumption that examples are independent and identically distributed, which makes generalization possible. [5]

**I/O-bound**: Describes work whose speed is limited by waiting for input and output, such as network requests or disk reads. [2]

**Imbalanced data**: Data in which one class is much rarer than the others. [7]

**Impurity**: A measure of how mixed the classes (or values) are in a tree node; splits are chosen to reduce it. [6]

**Imputation**: Replacing missing values with estimated values, such as the median of a column or the most frequent category. [3]

**In-context learning**: The ability of a language model to perform a task from instructions or examples given in the prompt, without any change to its parameters. [12]

**Independence**: Two events are independent if knowing one gives no information about the other: P(A | B) = P(A). [4]

**Index (pandas)**: The labels of the rows of a DataFrame or Series. [3]

**Indicator column**: A boolean column that records whether a value was originally missing, so that a model can learn from the missingness. [3]

**Inertia**: The total squared distance between examples and their cluster centroid, minimized by K-Means. [6]

**Inference**: Using a trained model to make predictions on new data. [5]

**Instruction tuning**: Training a pretrained language model on examples of instructions paired with good responses, so that it follows instructions helpfully. [12]

**Interaction (between features)**: A situation in which the effect of one feature depends on the value of another. [6]

**Intercept**: The constant term of a linear model: the prediction when all features are zero. [6]

**Interquartile range (IQR) rule**: An outlier detection rule that flags values more than 1.5 times the interquartile range below the first quartile or above the third quartile. [3]

**Irreducible error**: The part of the target that no model can predict from the available features (noise). [5]

## J

**Join**: Combining two tables on a key. An inner join keeps only matching keys, a left join keeps all rows of the left table, an outer join keeps all rows of both. [3]

**Joint probability**: The probability that two events both happen. [4]

**JSON Schema**: A standard format for describing the structure of JSON data. Used by LLM providers to define structured outputs and tool parameters. [15]

**Jupyter notebook**: A document that mixes code, outputs, charts and text, executed cell by cell by a kernel. [2]

## K

**K-fold cross-validation**: Cross-validation that splits the data into k folds and validates on each fold in turn. [7]

**K-Means**: A clustering algorithm that assigns each example to the nearest of k centroids and moves centroids to the mean of their examples, repeatedly. [6]

**k-means++**: An initialization of K-Means that chooses well-spread starting centroids. [6]

**k-nearest neighbors (k-NN)**: A method that predicts from the k most similar training examples. [6]

**Kernel (Jupyter)**: The running process that executes the cells of a notebook and keeps their variables in memory. [2]

**Kernel trick**: Computing similarities as if data were mapped into a higher-dimensional space, letting SVMs draw curved boundaries. [6]

## L

**L1 penalty**: The sum of the absolute values of the coefficients; used by Lasso. [6]

**L2 penalty**: The sum of the squared coefficients; used by Ridge. [6]

**Label**: The correct answer associated with a training example in supervised learning. In pandas, a label is also the name of a row or a column. [5]

**Label definition**: A precise, written statement of what a label means (for example, which events count as churn), part of framing a learning problem. [5]

**Large language model (LLM)**: A foundation model trained on very large amounts of text to predict the next token. A single LLM can summarize, translate, classify, extract, answer questions and write code. [12]

**Lasso regression**: Linear regression with an L1 penalty, which sets some coefficients exactly to zero. [6]

**Law of large numbers**: The average of a large random sample is close to the average of the population. [4]

**Lax mode**: Pydantic's default validation mode, which converts compatible values (such as the string "42" to the integer 42). [2]

**Leaf**: A terminal node of a decision tree, which gives the prediction. [6]

**Learning curve**: A plot of training and validation scores against the amount of training data, used to diagnose under- and overfitting. [7]

**Learning rate**: The size of each gradient-descent step, or of each correction in gradient boosting. Too small is slow; too large diverges. [4]

**Library (Python project)**: A Python project that other code imports. Libraries declare wide dependency ranges. [2]

**LightGBM**: A fast, histogram-based gradient boosting library from Microsoft. [6]

**Likelihood**: The probability that a model assigns to the data that was actually observed. [4]

**Linear regression**: A model that predicts a number as a weighted sum of features plus an intercept. [6]

**Lockfile**: A file that records the exact versions and hashes of every package in a project's dependency tree, so that the environment can be reproduced. [2]

**Log loss (cross-entropy)**: The negative log-likelihood of the true labels under the predicted probabilities. It punishes confident mistakes heavily and trains classifiers and language models. [4]

**Log-odds**: The logarithm of the odds; the score computed by logistic regression. [6]

**Logarithm**: log(x), the inverse of the exponential function; it turns products into sums and very small numbers into manageable ones. [4]

**Logistic regression**: A classifier that passes a linear score through a sigmoid to produce a probability, trained with log loss. [6]

**Logits**: The raw scores a model computes for each class before the softmax turns them into probabilities. [4]

**Long format**: A table layout with one row per observation, such as one row per customer and month. [3]

## M

**Machine learning (ML)**: The part of AI in which systems learn their behavior from data, instead of following rules written by a programmer. [5]

**Macro, micro and weighted averages**: Ways to combine per-class metrics: macro treats classes equally, weighted by frequency, micro pools all decisions. [7]

**Matplotlib**: The foundational plotting library of Python, built around figures and axes. [3]

**Matrix**: A two-dimensional array of numbers. [3]

**Maximum likelihood**: Choosing the parameters that make the observed data most probable; equivalent to minimizing the negative log-likelihood. [4]

**Mean**: The average of a set of values: their sum divided by their count. Sensitive to extreme values. [3]

**Mean absolute error (MAE)**: The average absolute difference between predictions and true values, in the target's unit. [7]

**Mean absolute percentage error (MAPE)**: The average absolute error as a percentage of the true value; unstable near zero. [7]

**Mean squared error (MSE)**: The average of squared prediction errors; punishes large errors more. [6]

**Median**: The middle value of a sorted set of values. A robust description of a typical value for skewed data. [3]

**Method chaining**: Writing a sequence of transformations as consecutive method calls, each returning a new object, forming one readable pipeline. [3]

**Min-max scaling**: Scaling each feature to the range 0 to 1. [7]

**Mini-batch**: A small random subset of the training examples used to estimate the gradient at one training step. [4]

**Missing at random (MAR)**: Missing values whose probability of being missing depends on other observed data, but not on the missing value itself. [3]

**Missing completely at random (MCAR)**: Missing values whose probability of being missing is unrelated to any data. [3]

**Missing not at random (MNAR)**: Missing values whose probability of being missing depends on the missing value itself. Ignoring them biases conclusions. [3]

**Missing value**: An absent value, represented in pandas as NaN, NaT or NA depending on the type. [3]

**Model family**: The set of functions a type of model can represent, such as all linear functions; training picks one member. [5]

**Model-based imputation**: Predicting missing values from other features with a model. [7]

**Module**: A single Python file that can be imported. [2]

**Multiclass classification**: Classification with more than two mutually exclusive classes. [5]

**Multicollinearity**: Strong correlation between features, which makes individual linear coefficients unstable. [6]

**Multilabel classification**: Classification in which an example can have several labels at once. [5]

**Multimodal**: Describes a model that accepts or produces more than one kind of data, such as text, images and audio. [12]

**Multinomial logistic regression**: Logistic regression extended to several classes with a softmax. [6]

## N

**Narrow AI**: An AI system that can only perform the specific task it was built for. [1]

**ndarray**: NumPy's n-dimensional array: numbers of a single dtype in a contiguous block of memory, described by a shape and strides. [3]

**Near-duplicate**: Records that describe the same entity with small differences, such as formatting or timestamps. [3]

**Nested cross-validation**: Running hyperparameter tuning inside each fold of an outer cross-validation, for an unbiased estimate of a tuned procedure. [7]

**Neural network**: A mathematical function made of many simple units organized in layers, whose behavior is determined by parameters learned from data. [8]

**No free lunch theorem**: The result that no learning algorithm is best for every problem; what works depends on the data. [5]

**Node**: A point in a decision tree where a question splits the examples. [6]

**Norm**: The length of a vector. The Euclidean (L2) norm is the square root of the sum of squares; the L1 norm is the sum of absolute values. [4]

**Normal distribution**: The bell-shaped (Gaussian) distribution described by a mean and a standard deviation. [4]

**Normalization (of a vector)**: Dividing a vector by its length so that it has length 1; after normalization, cosine similarity equals the dot product. [4]

**NumPy**: The fundamental Python library for fast arrays of numbers and the operations on them. [3]

## O

**Observability**: The ability to understand what happens inside a running system from the data it emits: logs, metrics and traces. [29]

**Odds**: The probability of an event divided by the probability of its opposite. [6]

**Odds ratio**: The factor by which the odds are multiplied when a feature increases by one unit: exp(coefficient) in logistic regression. [6]

**One-hot encoding**: Encoding a categorical feature as one binary column per category. [7]

**Open-weight model**: A model whose trained parameters are published, so that anyone can download it and run it on their own hardware. [37]

**Ordinal encoding**: Encoding categories as integers; correct when categories are ordered. [7]

**Ordinary least squares**: Fitting a linear model by minimizing the sum of squared errors. [6]

**Orthogonal**: Describes perpendicular vectors, whose dot product is zero. [4]

**Out-of-bag examples**: In bagging, the examples left out of a model's bootstrap sample, usable as a free validation set. [6]

**Outlier**: A value far from the other values. It may be an error or a real and important observation. [3]

**Overfitting**: Fitting the noise of the training data: low training error, much higher error on new data. [5]

## P

**Package (Python)**: A directory of modules that can be imported as a unit; also a distributable project published on PyPI. [2]

**pandas**: The main Python library for tabular data, built around the DataFrame. [3]

**Parameter**: A number inside a model that is adjusted during training. Large models have billions of parameters. Also called a weight. [8]

**Parametrization**: In pytest, running the same test function with several sets of inputs. [2]

**Parquet**: A compressed, typed, columnar file format, much faster to read than CSV and able to load only selected columns. [3]

**Parse, don't validate**: The design principle of converting untrusted input into types that can only hold valid data, at the boundary of a system. [2]

**Partial dependence plot**: A plot of how the average prediction changes as one feature varies, showing the shape of the relationship the model learned. [7]

**Partial derivative**: The derivative of a function of several variables with respect to one variable, all others held fixed. [4]

**Penalty (regularization)**: A term added to the loss that grows with the size of the parameters, discouraging complexity. L1 and L2 are the classic penalties. [5]

**Permutation importance**: The drop in a model's validation score when one feature's values are shuffled; a reliable, model-agnostic importance measure. [7]

**Pipeline**: A chain of preprocessing steps and a model fitted and used as one object, which prevents leakage and training-serving skew. [7]

**Polars**: A fast DataFrame library written in Rust, with an expression-based API and query optimization. [3]

**Polynomial features**: Extra features made of powers and products of the original features, letting linear models fit curves and interactions. [6]

**Population**: The full set of cases you want to draw conclusions about, of which a dataset is a sample. [4]

**Precision**: The share of predicted positives that are correct. [7]

**Precision at k**: The share of the k highest-ranked items that are actually positive; suited to problems where only the top of a ranking is acted on. [5]

**Precision-recall curve**: A plot of precision against recall for all thresholds. [7]

**Principal component**: A direction of large variance found by PCA. [6]

**Principal component analysis (PCA)**: A method that re-expresses data along the directions of largest variance, to compress or visualize it. [6]

**Probability density**: The function that describes a continuous distribution; areas under it give probabilities. [4]

**Probability distribution**: A description of the possible values of a random variable and how likely each is. [4]

**Prompt**: The input given to a language model: instructions, context, examples and the user's request. [14]

**Prompt injection**: An attack in which text written by an attacker, sent directly or hidden in content the model processes, manipulates a language model into ignoring or changing its instructions. [30]

**Protocol**: A type that describes the methods an object must have, regardless of its class (structural typing). Useful for swapping real and fake implementations. [2]

**Pseudo-random numbers**: Numbers that look random but are produced deterministically from a seed, so that a sequence can be reproduced. [3]

**Pure function**: A function whose output depends only on its inputs and that has no side effects. Easy to test and reuse. [2]

**Pydantic**: A Python library that validates, converts and serializes data based on type hints, and generates JSON Schema. [2]

**pydantic-settings**: A companion package of Pydantic that loads typed, validated configuration from environment variables and .env files. [2]

**pyproject.toml**: The standard configuration file of a Python project: metadata, dependencies, build backend and tool settings. [2]

**pytest**: The most widely used Python testing framework, based on plain assert statements, fixtures and parametrization. [2]

**Python Package Index (PyPI)**: The public repository from which Python packages are installed. [2]

## Q

**Quantile**: A value below which a given fraction of the data falls. The 95th percentile is the value below which 95% of the values fall. [3]

**Quartile**: The 25th, 50th (median) and 75th percentiles, which split sorted data into four equal parts. [3]

## R

**Random forest**: An ensemble of decision trees trained on bootstrap samples with random feature subsets at each split, averaged. [6]

**Random search**: Hyperparameter search that samples configurations at random from ranges. [7]

**Random variable**: A quantity whose value is uncertain, such as whether a customer will churn. [4]

**Ranking**: Ordering items by relevance, as in search, recommendations and retrieval. [5]

**RBF kernel**: The radial basis function kernel, the most common SVM kernel; its gamma parameter controls how local similarity is. [6]

**Reasoning model**: A language model trained to work through intermediate reasoning steps before giving its final answer, which improves results on complex problems at the cost of more tokens and time. [12]

**Recall**: The share of actual positives that the model finds; also called sensitivity or true positive rate. [7]

**Regression**: Supervised learning that predicts a number. [5]

**Regularization**: Any technique that reduces overfitting by discouraging excessive model complexity. [5]

**Reinforcement learning (RL)**: Learning which actions lead to high rewards through interaction with an environment, by trial and error. [12]

**Reproducibility**: The ability to obtain the same environment, data processing and results again, on another machine or at another time. [36]

**Resampling**: Changing the class balance of training data by duplicating, removing or synthesizing examples. [7]

**Reshaping**: Changing the shape of an array, or the layout of a table between long and wide formats, without changing its values. [3]

**Residual**: The difference between a true value and a prediction. [7]

**Responsible AI**: The practice of developing and using AI in ways that are fair, safe, transparent, privacy-preserving and accountable. [1]

**Retrieval**: Finding the information, such as documents or passages, that is relevant to a request, so that it can be given to a model as context. [18]

**Reward**: In reinforcement learning, a numerical signal that tells the agent how good an action or an outcome was. [12]

**Ridge regression**: Linear regression with an L2 penalty, which shrinks all coefficients. [6]

**Robust scaling**: Scaling with the median and interquartile range, less sensitive to outliers. [7]

**ROC AUC**: The area under the ROC curve: the probability that a random positive gets a higher score than a random negative. [7]

**ROC curve**: A plot of the true positive rate against the false positive rate for all thresholds. [7]

**Root mean squared error (RMSE)**: The square root of the mean squared error, in the target's unit; sensitive to large errors. [7]

**Ruff**: A fast Python linter and formatter. [2]

## S

**Sample**: The subset of a population that you actually observe. [4]

**Sampling bias**: A distortion caused by the way data was collected, which makes it unrepresentative of the population a model will face. [5]

**Sampling variability**: The way a statistic changes from one sample to another; it shrinks as samples grow. [4]

**Scalar**: A single number; an array with zero axes. [3]

**seaborn**: A statistical plotting library built on Matplotlib that creates common charts from DataFrames in one call. [3]

**Seed**: The starting value of a pseudo-random number generator. The same seed always produces the same sequence. [3]

**Self-supervised learning**: Learning from labels created automatically from the data itself, for example predicting the next word of a text. It is how language models are pretrained. [12]

**Semantic versioning**: A versioning convention, MAJOR.MINOR.PATCH, in which the major number changes for incompatible changes, the minor for compatible features and the patch for fixes. [2]

**Serialization**: Converting an object to a format that can be stored or transmitted, such as a dictionary or JSON. [2]

**Series**: A one-dimensional labeled array in pandas; each column of a DataFrame is a Series. [3]

**SHAP values**: Per-prediction contributions of each feature, a popular way to explain tree models. [7]

**Shape**: The size of an array along each of its axes, such as (32, 3, 224, 224) for a batch of 32 color images. [3]

**Sigmoid**: The function 1 / (1 + exp(-z)), which turns any score into a probability between 0 and 1. [4]

**Silhouette score**: A measure from -1 to 1 of how much closer examples are to their own cluster than to the nearest other cluster. [6]

**Simple imputation**: Replacing missing values with a statistic such as the median or the most frequent value. [7]

**Skewed distribution**: A distribution with a long tail on one side, such as incomes or response times. Its mean is pulled toward the tail. [3]

**Softmax**: The function that turns a vector of scores into probabilities that are positive and sum to 1. [4]

**Split-apply-combine**: The pattern behind grouping: split rows into groups, apply a computation to each group, and combine the results into a table. [3]

**src layout**: A project layout in which the package lives in a `src/` directory, so that tests import the installed package rather than local files. [2]

**Standard deviation**: A measure of how spread out values are around their mean. [3]

**Standard error**: The standard deviation of an estimate across possible samples; it measures the estimate's uncertainty. [4]

**Standardization**: Scaling a feature to mean 0 and standard deviation 1. [7]

**Static analysis**: Checking code for errors without running it, for example with type checkers such as mypy or Pyright. [2]

**Stochastic gradient descent (SGD)**: Gradient descent in which each step uses the gradient computed on a random mini-batch rather than the whole dataset. [4]

**Stratification**: Splitting data so that each part keeps the same class proportions. [5]

**Stratified k-fold**: K-fold cross-validation that preserves class proportions in each fold. [7]

**Stream**: A sequence of data delivered piece by piece as it becomes available, such as tokens of a model's answer. [13]

**Strict mode**: A Pydantic validation mode that rejects values of the wrong type instead of converting them. [2]

**Strides**: The number of bytes to skip in memory to move one step along each axis of an array. They let NumPy create views without copying. [3]

**String dtype**: The dedicated pandas type for text, displayed as `str`, which is the default for text columns in pandas 3. [3]

**Supervised learning**: Learning from examples that are paired with the correct answers, called labels. [5]

**Support vector machine (SVM)**: A classifier that finds the boundary with the widest margin between classes, optionally with kernels. [6]

**Support vectors**: The examples closest to an SVM's boundary, which alone determine it. [6]

## T

**Target**: The value a supervised model learns to predict; the label. [5]

**Target encoding**: Replacing each category with the average target of its training examples; requires cross-fitting to avoid leakage. [7]

**Target leakage**: Using a feature that is a consequence of the target or only known after it. [7]

**Task, experience and performance (T, E, P)**: Mitchell's definition of learning: performance P at task T improves with experience E. [5]

**Temporal leakage**: Using information from the future to predict the past, for example with a random split of time-ordered data. [7]

**Tensor**: An array with any number of dimensions. The main data structure of deep learning libraries. [3]

**Test set**: Data held out until the end and used once to estimate the performance of the final model. [5]

**Threshold (classification)**: The probability above which a classifier predicts the positive class. [7]

**Threshold tuning**: Choosing the decision threshold that best fits the business costs. [7]

**Tidy data**: A table organization in which each variable is a column and each observation is a row. [3]

**Time series**: Data indexed by time, with operations such as resampling, rolling windows and shifting. [3]

**Time series split**: Cross-validation that always validates on data later than the training data. [7]

**Tool**: A function or API that a language model can ask the application to call, to obtain information or to perform an action. [15]

**Train-test contamination**: Leakage caused by fitting preprocessing on data that includes the test set. [7]

**Training**: Finding parameter values that minimize the loss on the training data; also called fitting. [5]

**Training error**: The error of a model on its own training data; an optimistic estimate of generalization error. [5]

**Training set**: The data used to fit a model's parameters. [5]

**Training-serving skew**: A difference between how features are computed in training and in production. [7]

**Transformer**: The neural network architecture, introduced in 2017, that processes all positions of a sequence in parallel and relates them with attention. The basis of modern language models. [11]

**Transpose**: The operation that swaps the rows and columns of a matrix, written X.T in NumPy. [4]

**Transposing**: Swapping the axes of an array, for example turning rows into columns. [3]

**Tree size hyperparameters**: Maximum depth, minimum examples per leaf or per split, and maximum number of leaves: the settings that limit how far a tree grows. [6]

**Type hint**: An annotation that declares the expected type of a variable, parameter or return value. Not enforced by Python at runtime. [2]

## U

**Underfitting**: Being too simple to capture the real pattern: high error on both training and new data. [5]

**Universal function (ufunc)**: A NumPy function that operates element by element on whole arrays in native code, such as `np.exp` or arithmetic operators. [3]

**Unsupervised learning**: Learning structure from data that has no labels, for example finding groups of similar customers. [5]

**uv**: A fast Python tool that installs Python versions, creates virtual environments, resolves and locks dependencies and runs commands in a project environment. [2]

## V

**Validation curve**: A plot of training and validation scores against one hyperparameter. [7]

**Validation set**: Data used to make choices (models, features, hyperparameters) without touching the test set. [5]

**Variance**: In probability, the expected squared distance of a random variable from its mean. In model evaluation, the part of the error caused by sensitivity to the particular training sample. [4]

**Vector**: A one-dimensional array of numbers. [3]

**Vectorization**: Expressing a computation as operations on whole arrays instead of loops over elements, so that it runs in fast native code. [3]

**Version specifier**: A declaration of the versions of a package that a project accepts, such as `numpy>=2,<3`. [2]

**View**: An array that shares memory with another array. Modifying a view modifies the original. [3]

**Virtual environment**: An isolated directory of installed Python packages linked to an interpreter, so that each project has its own dependencies. [2]

## W

**Wheel**: A pre-built Python package archive for a specific Python version and platform, installed without compilation. [2]

**Wide format**: A table layout with one row per entity and one column per variable or time period. [3]

## X

**XGBoost**: A widely used gradient boosting library that became famous in machine learning competitions. [6]

## Z

**z-score rule**: An outlier detection rule that flags values more than about three standard deviations from the mean. [3]
