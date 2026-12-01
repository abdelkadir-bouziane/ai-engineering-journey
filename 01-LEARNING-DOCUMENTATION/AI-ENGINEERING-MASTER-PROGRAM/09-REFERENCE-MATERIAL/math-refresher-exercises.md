# Mathematics Refresher Exercises

Practice for **Chapter 4 of the ebook** (The Mathematics Behind Machine Learning). Each exercise has two parts: a small calculation **by hand** (on paper, to build intuition), then a **NumPy check** (to connect the formula with code). Everything uses only the mathematics of Chapter 4.

| | |
|---|---|
| **When** | Week 2, after reading Chapter 4, or any time a later chapter's mathematics feels unfamiliar |
| **Time** | About 90 minutes for all twelve; optional (not part of the weekly time budget) |
| **Environment** | Any environment with NumPy, for example the Week 2 code folder: `uv run python` |
| **Solutions** | [07-EXERCISE-SOLUTIONS/WEEK-02/math-refresher-solutions.md](../07-EXERCISE-SOLUTIONS/WEEK-02/math-refresher-solutions.md), with tested code |

If an exercise blocks you for more than 15 minutes, re-read the section named in its title, then try again before opening the solution.

---

## Vectors and Matrices (Sections 4.2 and 4.3)

### M1: Length and Distance · 5 min

Let `a = [3, 4]` and `b = [1, 1]`.

1. By hand: the length of `a`, the length of `b`, and the Euclidean distance between them.
2. NumPy: check with `np.linalg.norm`.

### M2: Dot Product and Cosine Similarity · 10 min

With the same vectors:

1. By hand: `dot(a, b)` and the cosine similarity of `a` and `b`. Are they pointing in similar directions?
2. NumPy: write `cosine_similarity(a, b)`, then `normalize(v)` (divide by the length), and check that the dot product of the two normalized vectors equals their cosine similarity.
3. Explain in one sentence why semantic search often normalizes embeddings once, at indexing time.

### M3: All Predictions at Once · 10 min

A linear model predicts a flat's price from its surface (m²) and number of rooms, with weights `w = [2000, 10000]` and bias `b = 30000`. Three flats: `[50, 2]`, `[80, 3]`, `[120, 4]`.

1. By hand: the prediction for the first flat.
2. NumPy: put the flats in a matrix `X` of shape (3, 2) and compute all predictions with one expression. What is the shape of the result?

### M4: Shapes of a Matrix Product · 5 min

A layer of a language model multiplies a batch of 32 token vectors of dimension 768 by a weight matrix of shape (768, 3072).

1. What is the shape of the result? How many multiply-and-add operations does the product take?
2. NumPy: check the shape with matrices of ones. What error do you get if you multiply in the wrong order?

---

## Derivatives and Gradients (Sections 4.4 to 4.6)

### M5: A Derivative, Checked Numerically · 10 min

Let `f(x) = x^3 - 2x`.

1. By hand: the derivative `f'(x)`, and its value at `x = 2`.
2. NumPy: write `numerical_derivative(f, x, h=1e-5)` using the central difference `(f(x + h) - f(x - h)) / (2h)` and compare.

### M6: A Gradient · 10 min

Let `f(w1, w2) = w1^2 + 3 * w2^2`.

1. By hand: the gradient at `(1, 2)`. In which direction does the function increase fastest from that point, and which direction would gradient descent take?
2. NumPy: write `numerical_gradient(f, w)` that applies the central difference to each coordinate, and compare.

### M7: The Chain Rule · 10 min

1. By hand: reproduce the example of section 4.6: `y = (3x + 1)^2`, derivative at `x = 1`.
2. By hand: the derivative of `sigmoid(2x)` at `x = 0`, using `sigmoid'(z) = sigmoid(z) * (1 - sigmoid(z))` and the chain rule.
3. NumPy: check both with your `numerical_derivative`.

---

## Gradient Descent (Section 4.7)

### M8: Reproduce the Worked Example · 10 min

1. Write `gradient_descent_1d(start, learning_rate, steps)` for `f(w) = (w - 3)^2` and reproduce the table of section 4.7 (start 0, learning rate 0.1).
2. Count the steps needed to get within 0.01 of the minimum. Does it match the chapter?
3. Try learning rates of 1.0 and 1.1 and describe what happens. Explain why with the update formula.

### M9: Linear Regression by Gradient Descent · 15 min

1. Generate 200 examples: `X = rng.normal(size=(200, 2))` with `rng = np.random.default_rng(0)`, and `y = X @ [1.5, -2.0] + 0.5 + noise` with noise of standard deviation 0.1.
2. Write `fit_linear_gd(X, y, learning_rate=0.1, steps=2000)` that minimizes the mean squared error of `X @ w + b`. The gradient of the mean squared error with respect to `w` is `2/n * X.T @ (X @ w + b - y)`; with respect to `b`, it is `2/n * sum(X @ w + b - y)`.
3. Compare with the exact least-squares solution from `np.linalg.lstsq`.

---

## Probability and Statistics (Sections 4.8 and 4.9)

### M10: Bayes and Base Rates · 10 min

1. By hand: reproduce the fraud example of section 4.8 (recall 99%, false positive rate 1%, fraud rate 1 in 1,000). What share of flagged transactions are fraud?
2. Write `precision_from_rates(base_rate, recall, false_positive_rate)` and compute the same share when fraud is 1 transaction in 100. What do you conclude about evaluating a model on a dataset whose positive rate differs from production?

### M11: How Precise Is a Test Score? · 10 min

1. By hand: the approximate 95% interval for an accuracy of 90% measured on 100 test examples (the standard error of a proportion is `sqrt(p * (1 - p) / n)`), and on 10,000 examples.
2. NumPy: simulate 10,000 test sets of 100 examples for a model whose true accuracy is 90% (`rng.binomial(100, 0.9, size=10_000) / 100`) and compare the spread with your calculation.

---

## Losses and Probabilities (Section 4.10)

### M12: Cross-Entropy and a Stable Softmax · 15 min

1. By hand (with a calculator): the cross-entropy loss when the true answer is "yes" and the model predicts 0.9, 0.1 and 0.001.
2. NumPy: write `softmax(logits)` and apply it to `[2.0, 1.0, 0.1]`.
3. Apply your function to `[1000.0, 1001.0]`. If you get `nan`, fix it: subtracting the largest logit from all logits does not change the result (why?) and avoids overflow.
