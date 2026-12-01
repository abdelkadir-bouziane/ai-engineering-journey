# Chapter 4: The Mathematics Behind Machine Learning

Many software engineers approach machine learning with a quiet worry about the mathematics. The good news is that the mathematics you need to *understand* and *use* machine learning well is limited, concrete and mostly visual. You do not need to prove theorems. You need to know what a vector and a matrix are, what a derivative and a gradient tell you, how gradient descent uses them to improve a model, and enough probability and statistics to reason about uncertainty and to read evaluation results honestly.

This chapter explains exactly those ideas, intuition first and formulas second, with examples taken from the kind of data you will meet in the program. Every later chapter relies on it. Linear models and neural networks are built from vectors and matrices (Chapters 6 and 8). Training is gradient descent (Chapters 8 and 9). Embeddings and vector search are dot products and distances (Chapters 16 and 17). Classification losses and the outputs of language models are probabilities (Chapters 6 and 12). Evaluation is statistics (Chapters 7 and 27).

If a section feels familiar from your engineering studies, skim it and focus on the boxes that connect it to machine learning.

## 4.1 How to Read the Math in This Book

This book is designed to be read on an e-reader, where complex typeset formulas are hard to display. Formulas are therefore written in a simple plain-text notation, close to code:

| Notation | Meaning |
|---|---|
| `a * b` | a multiplied by b |
| `a^2` | a squared (a to the power 2) |
| `x_i` | the i-th element of x (x with subscript i) |
| `sum(...)` | the sum of the terms in parentheses |
| `sqrt(...)` | square root |
| `exp(z)` | e raised to the power z (e is about 2.718) |
| `log(z)` | natural logarithm of z (base e) |
| `y_hat` | a predicted value (statisticians write a "hat" over y) |

Vectors and matrices are named with ordinary letters, and the text always says which is which. When a formula appears in its own block, the text before or after it explains it in words. If you understand the sentence, you understand the formula.

## 4.2 Vectors: Data as Points and Directions

### What a vector is

A **vector** is an ordered list of numbers. A customer described by three features (monthly logins, number of support tickets, months since signup) is a vector of three numbers, such as `[42, 3, 18]`. The number of elements is the vector's **dimension**. In Chapter 3, you saw that NumPy represents a vector as a one-dimensional array.

Vectors have two useful interpretations. As a **point**, the vector `[42, 3, 18]` is a location in a three-dimensional space where each axis is one feature. Customers who behave similarly are close to each other in this space. As an **arrow**, a vector has a direction and a length, starting from the origin. The second view becomes important for embeddings (Chapter 16), where the *direction* of a vector encodes the meaning of a text.

Most data in machine learning lives in spaces with many dimensions: tens of features for a tabular model, hundreds or thousands for an embedding. You cannot picture 768 dimensions, but every operation in this section works the same way in 3 or 768 dimensions, so intuition built in two or three dimensions transfers.

### Basic operations

Adding two vectors of the same dimension adds them element by element. Multiplying a vector by a number (a **scalar**) multiplies every element. These are exactly the vectorized operations of NumPy.

```text
[1, 2, 3] + [10, 20, 30] = [11, 22, 33]
2 * [1, 2, 3]            = [2, 4, 6]
```

### Length and distance

The **length**, or **norm**, of a vector measures its size. The most common one, the **Euclidean norm** (also called the L2 norm), is the square root of the sum of the squared elements: the Pythagorean theorem generalized to any dimension.

```text
length([3, 4]) = sqrt(3^2 + 4^2) = sqrt(25) = 5
```

The **distance** between two points is the length of their difference. Distances are the basis of algorithms that compare examples, such as k-nearest neighbors and K-Means clustering (Chapter 6). A second norm also appears often: the **L1 norm**, the sum of the absolute values of the elements, sometimes called the Manhattan distance because it measures how far you walk on a grid of streets.

> **In practice:** distances are dominated by the features with the largest numbers. If one feature is a yearly revenue in euros (thousands) and another is a satisfaction score (1 to 5), the revenue decides almost everything. This is why features are often **scaled** before distance-based algorithms are used (Chapter 7).

### The dot product

The **dot product** of two vectors of the same dimension multiplies them element by element and adds the results:

```text
dot([1, 2, 3], [4, 5, 6]) = 1*4 + 2*5 + 3*6 = 32
```

The dot product is the single most important operation in machine learning, for two reasons.

First, it is a **weighted sum**. If `x` is a vector of features and `w` is a vector of weights, `dot(w, x)` combines the features, each multiplied by its weight. This is the heart of linear regression, logistic regression and every neuron of a neural network.

Second, it measures **alignment**. Geometrically, the dot product equals the product of the two lengths times the cosine of the angle between the vectors. Two vectors pointing in the same direction have a large positive dot product; perpendicular vectors (an angle of 90 degrees) have a dot product of zero, and are called **orthogonal**; opposite vectors have a negative dot product.

### Cosine similarity

Dividing the dot product by the two lengths keeps only the angle information. The result is the **cosine similarity**, a number between -1 and 1:

```text
cosine(a, b) = dot(a, b) / (length(a) * length(b))
```

A value near 1 means "pointing the same way", near 0 means "unrelated", near -1 means "opposite". Cosine similarity ignores the lengths of the vectors, which is often what you want: a long document and a short one about the same topic should be considered similar. This is the main similarity measure of semantic search (Chapter 16), and you computed it with NumPy in Week 1. If vectors are first **normalized** to length 1, the cosine similarity is simply their dot product.

## 4.3 Matrices: Tables and Transformations

### A matrix is a table of numbers

A **matrix** is a rectangular table of numbers with rows and columns. Its shape is written `(rows, columns)`. In machine learning, the most common matrix is the **data matrix**, usually called `X`: one row per example and one column per feature. A dataset of 1,000 customers with 3 features is a matrix of shape `(1000, 3)`. Each row is a vector: one customer.

### Matrix-vector multiplication: all predictions at once

Suppose a linear model predicts something from three features with weights `w = [0.5, -2.0, 0.1]`. For one customer `x`, the prediction is `dot(w, x)`. For all customers at once, you multiply the data matrix by the weight vector: the result is a vector with one dot product per row, one prediction per customer.

```text
X (1000, 3)  @  w (3,)  ->  predictions (1000,)
```

The `@` symbol is Python's matrix multiplication operator, the notation used in NumPy and PyTorch, and it is used in this book too. This one operation computes a thousand weighted sums. On a GPU, it can compute millions in a few milliseconds, which is the real reason modern AI is possible: almost all of the work of a neural network is matrix multiplication, and GPUs are machines built for it.

### Matrix-matrix multiplication

Multiplying a matrix of shape `(a, b)` by a matrix of shape `(b, c)` gives a matrix of shape `(a, c)`. Each element of the result is the dot product of a row of the first matrix and a column of the second. The inner dimensions must match, and they disappear. You met this rule in Week 1 with the "linear layer":

```text
inputs (32, 768) @ weights (768, 10) -> outputs (32, 10)
```

Read it as "32 examples, each with 768 input features, are transformed into 32 examples with 10 output features". A neural network is a sequence of such transformations, with simple non-linear functions between them (Chapter 8).

Matrix multiplication is not commutative: `A @ B` is generally different from `B @ A`, and often one of them is not even defined because the shapes do not match.

### Transpose

The **transpose** of a matrix swaps its rows and columns: a `(1000, 3)` matrix becomes `(3, 1000)`. It is written `X.T` in NumPy. Transposes appear constantly in formulas, often just to make shapes match, for example to compute all similarities between two sets of vectors: `queries @ documents.T`.

### Matrices as transformations

There is a second, geometric way to see a matrix: as a **transformation** of space. Multiplying vectors by a matrix can rotate, stretch, shrink or project them. This view explains why neural networks are powerful: each layer transforms the representation of the data into a new space in which the next step (for example, separating churners from loyal customers) becomes easier. Chapter 8 develops this idea.

### Tensors

A **tensor** is the generalization to any number of dimensions: a scalar has 0 dimensions, a vector 1, a matrix 2, and a batch of color images 4 (Chapter 3). Deep learning libraries are named after them (TensorFlow) or build on them (PyTorch's central object is the tensor). The rules you learned for shapes and matrix multiplication extend to tensors.

## 4.4 Functions, Derivatives and Slopes

### Why derivatives matter

Training a model means adjusting its parameters to reduce its errors. To know *in which direction* to adjust each parameter, you need to know how the error changes when the parameter changes a little. That is exactly what a derivative tells you.

### The derivative as a slope

Consider a function `f` of one variable, such as `f(x) = x^2`. Its **derivative** at a point is the **slope** of the function at that point: how much `f` changes for a tiny change in `x`. Formally, it is the limit of the ratio "change in f" divided by "change in x" as the change in x becomes infinitely small. In practice, you can approximate it numerically:

```text
derivative ~ (f(x + h) - f(x)) / h   for a small h
```

For `f(x) = x^2`, the derivative is `2*x`. At `x = 3`, the slope is 6: increasing `x` slightly increases `f` about six times as much. At `x = -3`, the slope is -6: increasing `x` *decreases* `f`. At `x = 0`, the slope is 0: the function is flat, at its minimum.

That last observation is the key idea of optimization: **at a minimum, the derivative is zero**, and the sign of the derivative tells you which way is downhill.

### A few rules

You will rarely compute derivatives by hand, because libraries do it automatically (Chapter 9), but a few rules make the formulas readable:

| Function | Derivative |
|---|---|
| a constant | 0 |
| `a * x` | `a` |
| `x^n` | `n * x^(n-1)` |
| `exp(x)` | `exp(x)` |
| `log(x)` | `1 / x` |
| `f(x) + g(x)` | sum of the two derivatives |

## 4.5 Partial Derivatives and the Gradient

### Functions of many variables

A model's error depends on all its parameters at once: two for a tiny linear model, billions for a large language model. A function of several variables has a **partial derivative** for each variable: the slope in the direction of that variable, with all the others held fixed.

For example, for a function `f(a, b) = a^2 + 3*b`, the partial derivative with respect to `a` is `2*a` (treat `b` as a constant), and the partial derivative with respect to `b` is 3.

### The gradient

The **gradient** collects all partial derivatives into one vector. For `f(a, b)` above, the gradient is `[2*a, 3]`. The gradient has a beautiful geometric meaning: it points in the direction in which the function **increases fastest**, and its length tells how steep that increase is. Its opposite, the **negative gradient**, points in the direction of steepest decrease.

Picture the error of a model with two parameters as a landscape of hills and valleys, where your position is the current pair of parameter values and the altitude is the error. The negative gradient is the direction a ball would roll from where you stand. Training a model is rolling downhill in this landscape, in millions of dimensions.

## 4.6 The Chain Rule

Models are built by composing simple functions: a neural network applies a linear transformation, then a non-linear function, then another linear transformation, and so on, and finally a loss function compares the result with the correct answer. To compute how the final loss depends on a parameter deep inside this chain, you need the **chain rule**.

The chain rule says that the derivative of a composition is the **product of the derivatives along the chain**. If `y` depends on `u`, and `u` depends on `x`, then:

```text
dy/dx = dy/du * du/dx
```

Read `dy/dx` as "the rate of change of y with respect to x". Intuitively: if `u` changes 3 times as fast as `x`, and `y` changes 2 times as fast as `u`, then `y` changes 6 times as fast as `x`.

A small example. Let `u = 3*x + 1` and `y = u^2`. Then `du/dx = 3` and `dy/du = 2*u`. By the chain rule, `dy/dx = 2*u * 3 = 6*(3*x + 1)`. At `x = 1`, `u = 4` and `dy/dx = 24`.

**Backpropagation**, the algorithm that trains neural networks (Chapter 8), is nothing more than the chain rule applied systematically from the loss back to every parameter, reusing intermediate results so that the gradient for millions of parameters costs about as much as one extra pass through the network.

## 4.7 Gradient Descent

### The algorithm

**Gradient descent** is the method used to train almost every model in this book. It is simple:

```text
1. Start with some parameter values (often random).
2. Compute the loss on the training data.
3. Compute the gradient of the loss with respect
   to every parameter.
4. Move every parameter a small step in the
   direction of the negative gradient:
     parameter = parameter - learning_rate * gradient
5. Repeat from step 2 until the loss stops improving.
```

The **learning rate** controls the size of each step. It is one of the most important settings in machine learning, called **hyperparameters** because they are chosen by you rather than learned from data.

### A worked example

Take the function `f(w) = (w - 3)^2`, whose minimum is at `w = 3`. Its derivative is `2*(w - 3)`. Start at `w = 0` with a learning rate of 0.1:

| Step | w | Gradient `2*(w-3)` | New w |
|---|---|---|---|
| 1 | 0.00 | -6.00 | 0.60 |
| 2 | 0.60 | -4.80 | 1.08 |
| 3 | 1.08 | -3.84 | 1.46 |
| 4 | 1.46 | -3.07 | 1.77 |

Each step moves `w` toward 3, and the steps get smaller as the slope flattens near the minimum. After 26 steps, `w` is within 0.01 of 3.

### Choosing the learning rate

If the learning rate is **too small**, training is very slow. If it is **too large**, each step overshoots the minimum: in the example above, a learning rate of 1.1 makes `w` jump from one side of the valley to the other, further each time (6.6, then -1.3, then 8.2, then -3.2, then 10.5), and the loss explodes. The right value depends on the problem, and modern optimizers (Chapter 9) adapt the step size automatically for each parameter.

### Local minima and the shape of the landscape

For some models, such as linear and logistic regression, the loss landscape is a single bowl, called **convex**: any downhill path leads to the same, global minimum. For neural networks, the landscape is **non-convex**, full of valleys, plateaus and saddle points. Gradient descent may end in a *local* minimum. Remarkably, for large neural networks this matters much less than it seems: most of the minima that training finds are good enough, a fact supported by experience more than by complete theory.

### Stochastic and mini-batch gradient descent

Computing the gradient on the entire training set at every step is expensive when there are millions of examples. **Stochastic gradient descent (SGD)** estimates the gradient from a small random subset of examples at each step, called a **mini-batch**. Each step is noisy but cheap, and the noise even helps escape poor regions of the landscape. One pass over the whole training set is called an **epoch**. Chapter 9 covers these details for neural networks.

## 4.8 Probability Essentials

Machine learning models rarely output certainties. A spam filter outputs "probability of spam: 0.93"; a language model outputs a probability for every possible next token. Probability is the language of uncertainty, and you need its basic vocabulary.

### Random variables and distributions

A **random variable** is a quantity whose value is uncertain, such as the result of rolling a die, whether a customer will churn, or the response time of the next support ticket. Its **probability distribution** describes which values are possible and how likely each one is.

A **discrete** random variable takes separate values (churn or not; a category; a token). Its distribution assigns a probability to each value, and the probabilities sum to 1. A **continuous** random variable can take any value in a range (a duration, a price). Its distribution is described by a **probability density**: the probability of falling within an interval is the area under the density curve over that interval.

Three distributions appear again and again:

- The **Bernoulli** distribution describes a single yes/no event with probability `p` of "yes". Binary classification models predict `p`.
- The **categorical** distribution generalizes it to several outcomes with probabilities that sum to 1. Multiclass classifiers, and language models choosing the next token, predict a categorical distribution.
- The **normal** (or Gaussian) distribution is the familiar bell curve, described by its mean and standard deviation. Many measurement errors are roughly normal, and the normal distribution is used to initialize neural network weights and to model noise.

### Expectation and variance

The **expected value** (or mean) of a random variable is its long-run average: the sum of each value times its probability. The **variance** measures how spread out the values are around the mean: the expected squared distance from the mean. Its square root, the **standard deviation**, has the same unit as the variable and is easier to interpret.

### Joint and conditional probability

The probability that two events both happen is their **joint probability**. The probability of an event *given* that another event happened is a **conditional probability**, written `P(A | B)` and read "probability of A given B". For example, the probability of churn among customers who filed more than five support tickets is a conditional probability, and it may be much higher than the overall churn rate.

Two events are **independent** if knowing one tells you nothing about the other: `P(A | B) = P(A)`. Much of machine learning consists of discovering which features make the probability of the target change, that is, which features are *not* independent of it.

### Bayes' theorem and base rates

**Bayes' theorem** relates the two directions of a conditional probability:

```text
P(A | B) = P(B | A) * P(A) / P(B)
```

Its practical importance is best shown with an example. A fraud detector flags 99% of fraudulent transactions and wrongly flags only 1% of legitimate ones. Fraud is rare: 1 transaction in 1,000. A transaction is flagged. What is the probability that it is really fraud?

Out of 100,000 transactions, about 100 are fraudulent, and 99 of them are flagged. Of the 99,900 legitimate ones, 1% are wrongly flagged: 999. So among 1,098 flagged transactions, only 99 are fraud: about **9%**. A detector that sounds "99% accurate" produces alerts that are wrong more than 90% of the time, because the **base rate** of fraud is so low.

This reasoning is behind several warnings of Chapter 7: accuracy is misleading on imbalanced data, and the precision of a classifier depends heavily on how rare the positive class is.

## 4.9 Statistics: Learning from Samples

### Samples and populations

You never observe all the data that matters, only a **sample**: last quarter's customers, a test set of 2,000 examples, 50 evaluation questions. Statistics is the discipline of drawing conclusions about a larger **population** from a sample, and of measuring how uncertain those conclusions are.

The **law of large numbers** says that the average of a large random sample gets close to the true average of the population. The key word is *large*: with small samples, averages fluctuate a lot.

### Sampling variability and confidence intervals

If you measured the accuracy of a model on a different test set of the same size, you would get a slightly different number. This **sampling variability** shrinks as the sample grows, roughly in proportion to one divided by the square root of the sample size. The **standard error** quantifies it, and a **confidence interval** turns it into a range: an approximate 95% confidence interval for a mean is the sample mean plus or minus about two standard errors.

A practical rule follows. An accuracy of 90% measured on 100 test examples is compatible with a true accuracy anywhere between about 84% and 96%. Measured on 10,000 examples, the uncertainty shrinks to less than one percentage point. When two models differ by one point on a small test set, you usually cannot tell which one is better. This matters enormously when evaluating LLM applications on small evaluation sets (Chapter 27).

### Correlation is not causation

The **correlation** between two variables measures how strongly they move together, from -1 to 1. Correlation does not tell you that one causes the other. Customers who contact support often may churn more, but contacting support might not cause churn: both can be caused by a buggy product. Machine learning models exploit correlations; they predict well when the future resembles the past, but they do not, by themselves, tell you what will happen if you *change* something. Keep this in mind whenever a model's results are used to make decisions (Chapter 7, section 7.12).

## 4.10 Likelihood, Logarithms and Loss Functions

### Exponentials and logarithms

The **exponential** function `exp(x)` grows very fast and is always positive. The **logarithm** `log(x)` is its inverse, defined for positive numbers. Two properties make logarithms indispensable in machine learning:

- They turn products into sums: `log(a * b) = log(a) + log(b)`.
- They turn tiny numbers into manageable ones: the probability 0.000001 has a logarithm of about -13.8.

### Likelihood and the logic of training

Suppose a model predicts probabilities, and you have a dataset of examples with their correct answers. The **likelihood** of the model is the probability it assigns to the answers that actually occurred, across the whole dataset. A good model assigns high probability to what really happened. Training by **maximum likelihood** means choosing the parameters that make the observed data most probable.

Because examples are treated as independent, the likelihood is a **product** of many probabilities, which quickly becomes a number too small for a computer to represent. Taking the logarithm turns the product into a sum and avoids the problem. Finally, because optimization algorithms traditionally *minimize*, we minimize the **negative log-likelihood**. For classification, this quantity is called **log loss** or **cross-entropy**.

### Cross-entropy for one example

For one binary example, if the model predicts a probability `p` that the answer is "yes":

```text
loss = -log(p)        if the true answer is yes
loss = -log(1 - p)    if the true answer is no
```

If the true answer is "yes" and the model predicted 0.9, the loss is about 0.105. If it predicted 0.1, the loss is about 2.3. And if it predicted 0.001, the loss is about 6.9. Cross-entropy punishes confident mistakes very heavily, which pushes models to be not only right but appropriately confident. The same loss trains language models, with one difference: instead of yes/no, the "answer" is the actual next token among tens of thousands of possibilities (Chapter 12).

### Sigmoid and softmax: turning scores into probabilities

Models usually compute an unbounded score, then convert it into a probability. Two functions do this:

- The **sigmoid** function, `sigmoid(z) = 1 / (1 + exp(-z))`, squeezes any number into the range 0 to 1. A score of 0 becomes 0.5; large positive scores approach 1; large negative scores approach 0. Logistic regression is a linear score passed through a sigmoid (Chapter 6).
- The **softmax** function turns a vector of scores, one per class, into a categorical distribution: it exponentiates each score and divides by the sum of the exponentials, so the results are positive and sum to 1. Higher scores get higher probabilities. The scores before softmax are called **logits**. Every language model ends with a softmax over its vocabulary (Chapter 12).

## Key Takeaways

- A vector is a list of numbers, seen as a point or an arrow; a matrix is a table of vectors; shapes follow the rule `(a, b) @ (b, c) -> (a, c)`.
- The dot product is a weighted sum and a measure of alignment; cosine similarity is the dot product of normalized vectors, the core of semantic search.
- Distances are dominated by large-valued features, so features are often scaled before distance-based methods.
- Matrix multiplication computes many weighted sums at once; it is most of the work of neural networks and the reason GPUs matter.
- A derivative is a slope; the gradient collects the slopes of all parameters and points uphill; the chain rule multiplies derivatives along a composition, and backpropagation applies it systematically.
- Gradient descent repeatedly moves parameters against the gradient, with a learning rate that must be neither too small nor too large; mini-batches make it practical on large datasets.
- Probability describes uncertainty; base rates matter enormously, which is why "99% accurate" detectors of rare events can be wrong most of the time.
- Measurements on samples are uncertain; small test sets cannot distinguish small differences; correlation is not causation.
- Training by maximum likelihood minimizes the negative log-likelihood, called log loss or cross-entropy, which punishes confident mistakes; sigmoid and softmax turn scores into probabilities.
