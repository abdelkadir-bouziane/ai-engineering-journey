# Mathematics Refresher: Solutions

> Solutions to [09-REFERENCE-MATERIAL/math-refresher-exercises.md](../../09-REFERENCE-MATERIAL/math-refresher-exercises.md). The code is in [code/math-refresher/math_refresher.py](code/math-refresher/math_refresher.py); its 7 tests check every number below, including the worked examples of Chapter 4.

```bash
cd 07-EXERCISE-SOLUTIONS/WEEK-02/code/math-refresher
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" python math_refresher.py
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" pytest -p no:cacheprovider test_math_refresher.py
```

---

## M1: Length and Distance

By hand: `length(a) = sqrt(3^2 + 4^2) = sqrt(25) = 5`; `length(b) = sqrt(2)`, about 1.414; `a - b = [2, 3]`, so the distance is `sqrt(4 + 9) = sqrt(13)`, about 3.606.

```python
a, b = np.array([3.0, 4.0]), np.array([1.0, 1.0])
np.linalg.norm(a), np.linalg.norm(b), np.linalg.norm(a - b)   # 5.0, 1.414..., 3.605...
```

## M2: Dot Product and Cosine Similarity

By hand: `dot(a, b) = 3 + 4 = 7`; cosine = `7 / (5 * 1.414) = 0.99`. The vectors point in almost the same direction (an angle of about 8 degrees), although their lengths are very different.

```python
def cosine_similarity(a, b):
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))

def normalize(v):
    return v / np.linalg.norm(v)

normalize(a) @ normalize(b)   # 0.99, the same as cosine_similarity(a, b)
```

Semantic search compares a query with millions of documents. Normalizing every document vector once at indexing time (and the query once) turns each comparison into a plain dot product, the cheapest operation available, which vector databases and matrix hardware compute extremely fast.

## M3: All Predictions at Once

By hand: `2000 * 50 + 10000 * 2 + 30000 = 150,000`.

```python
X = np.array([[50.0, 2.0], [80.0, 3.0], [120.0, 4.0]])
X @ np.array([2000.0, 10000.0]) + 30000.0   # [150000. 220000. 310000.], shape (3,)
```

A (3, 2) matrix times a vector of 2 weights gives one prediction per row: 3 predictions in one expression. This is how every model predicts a whole batch at once.

## M4: Shapes of a Matrix Product

The inner dimensions must match (768 and 768); the result has the outer dimensions: **(32, 3072)**. Each of the 32 × 3,072 results is a dot product of length 768, so the product takes 32 × 768 × 3,072 = **75,497,472** multiply-and-add operations, for a single layer and a small batch. In the wrong order, `np.ones((768, 3072)) @ np.ones((32, 768))` raises `ValueError: matmul: Input operand 1 has a mismatch in its core dimension 0, ... (size 32 is different from 3072)`, because the inner dimensions, 3,072 and 32, do not match. Reading shapes is the first debugging skill for neural networks (Week 3).

## M5: A Derivative, Checked Numerically

By hand: `f'(x) = 3x^2 - 2`, so `f'(2) = 12 - 2 = 10`.

```python
def numerical_derivative(f, x, h=1e-5):
    return (f(x + h) - f(x - h)) / (2 * h)

numerical_derivative(lambda x: x**3 - 2 * x, 2.0)   # 10.0 (to 6 decimals)
```

The central difference uses points on both sides of `x`, which makes it much more accurate than `(f(x + h) - f(x)) / h`. Numerical gradients are how deep learning libraries are tested ("gradient checking").

## M6: A Gradient

By hand: the partial derivatives are `2 * w1` and `6 * w2`, so the gradient at (1, 2) is **(2, 12)**. The function increases fastest in that direction (mostly along `w2`, where the bowl is steeper); gradient descent moves the opposite way, toward (-2, -12) scaled by the learning rate.

```python
def numerical_gradient(f, w, h=1e-5):
    gradient = np.zeros_like(w, dtype=float)
    for i in range(w.size):
        step = np.zeros_like(w, dtype=float)
        step[i] = h
        gradient[i] = (f(w + step) - f(w - step)) / (2 * h)
    return gradient

numerical_gradient(lambda v: v[0] ** 2 + 3 * v[1] ** 2, np.array([1.0, 2.0]))   # [ 2. 12.]
```

## M7: The Chain Rule

1. With `u = 3x + 1`, `dy/dx = 2u * 3`; at `x = 1`, `u = 4`, so the derivative is **24**.
2. With `z = 2x`: `d sigmoid(z)/dx = sigmoid(z) * (1 - sigmoid(z)) * 2`. At `x = 0`, `sigmoid(0) = 0.5`, so the derivative is `0.5 * 0.5 * 2 = ` **0.5**.

Both numerical checks give 24.0 and 0.5. The second one is a tiny piece of backpropagation: the derivative of a sigmoid neuron with respect to its input, through the weight 2.

## M8: Reproduce the Worked Example

```python
def gradient_descent_1d(start, learning_rate, steps):
    path = [start]
    for _ in range(steps):
        w = path[-1]
        path.append(w - learning_rate * 2 * (w - 3))
    return path

gradient_descent_1d(0.0, 0.1, 4)   # [0.0, 0.6, 1.08, 1.46, 1.77] (rounded), as in the chapter
```

It takes **26 steps** to get within 0.01 of 3, as the chapter says. Why: each step computes `w - 0.1 * 2 * (w - 3)`, so the distance to 3 is multiplied by 0.8 at every step; starting at 3, the distance after n steps is `3 * 0.8^n`, which falls below 0.01 at n = 26.

With a learning rate of **1.0**, the distance is multiplied by `1 - 2 * 1.0 = -1`: `w` jumps between 0 and 6 forever (`[0.0, 6.0, 0.0, 6.0, 0.0]`). With **1.1**, it is multiplied by -1.2: the jumps grow and the algorithm **diverges** (`[0.0, 6.6, -1.32, 8.18, -3.22]`). A learning rate that is too large does not just slow training: it breaks it. In deep learning, a loss that suddenly becomes `nan` is often this phenomenon.

## M9: Linear Regression by Gradient Descent

```python
def fit_linear_gd(X, y, learning_rate=0.1, steps=2000):
    n, d = X.shape
    w, b = np.zeros(d), 0.0
    for _ in range(steps):
        error = X @ w + b - y
        w -= learning_rate * 2 / n * (X.T @ error)
        b -= learning_rate * 2 / n * error.sum()
    return w, b
```

```text
M9 gradient descent [ 1.495  -1.9881] 0.4997 | least squares [ 1.495  -1.9881  0.4997]
```

Gradient descent reaches the exact least-squares solution (to 6 decimals): close to the true values 1.5, -2.0 and 0.5, with small differences due to the noise. For linear regression, an exact formula exists; gradient descent matters because it also works for models without one, such as neural networks with billions of parameters. Note the vectorized gradient: `X.T @ error` computes the gradient for every weight at once.

## M10: Bayes and Base Rates

By hand, out of 100,000 transactions: 100 frauds, 99 flagged; 99,900 legitimate, 999 wrongly flagged; precision = 99 / (99 + 999) = **9.0%**.

```python
def precision_from_rates(base_rate, recall, false_positive_rate):
    flagged_positive = recall * base_rate
    flagged_negative = false_positive_rate * (1 - base_rate)
    return flagged_positive / (flagged_positive + flagged_negative)

precision_from_rates(0.001, 0.99, 0.01)   # 0.090
precision_from_rates(0.01, 0.99, 0.01)    # 0.5
```

The same detector, with the same recall and false positive rate, has a precision of 9% when fraud is 0.1% of transactions and 50% when it is 1%. Precision depends on the base rate: a model evaluated on a balanced or enriched test set will look far more precise than it will be in production. Always evaluate precision on data with the production base rate (or correct for it).

## M11: How Precise Is a Test Score?

By hand: for n = 100, the standard error is `sqrt(0.9 * 0.1 / 100) = 0.03`, so the interval is 0.90 ± 0.06: **84% to 96%**, as in section 4.9. For n = 10,000, the standard error is 0.003, so ± 0.6 percentage points.

```text
M11 n=100: 0.840 to 0.960; simulated 2.5%-97.5%: [0.84 0.95] | n=10,000: +/- 0.0060
```

The simulation agrees: the standard deviation of the 10,000 simulated accuracies is about 0.03. (The upper end of the simulated range, 0.95, is slightly below the formula's 0.96 because accuracies near 100% cannot spread as far upward; the formula is an approximation.) With 100 test examples, two models at 88% and 91% cannot be told apart. This is why the course compares models with cross-validation and paired comparisons, and why small LLM evaluation sets need care.

## M12: Cross-Entropy and a Stable Softmax

By hand: `-log(0.9) = 0.105`, `-log(0.1) = 2.303`, `-log(0.001) = 6.908`. The confident wrong answer costs 66 times more than the confident right one.

```python
def softmax(logits):
    shifted = logits - np.max(logits)
    exp = np.exp(shifted)
    return exp / exp.sum()

softmax(np.array([2.0, 1.0, 0.1]))        # [0.659 0.242 0.099]
softmax(np.array([1000.0, 1001.0]))       # [0.269 0.731]
```

Without the shift, `np.exp(1000)` overflows to infinity and the division gives `nan`. Subtracting the same constant from every logit multiplies every exponential by the same factor `exp(-constant)`, which cancels in the division, so the probabilities are unchanged; after subtracting the maximum, the largest exponent is `exp(0) = 1`, so nothing can overflow. Every deep learning library implements softmax and cross-entropy this way (often combined as "log-softmax"), which is why you should use the library's loss functions instead of writing `log(softmax(x))` yourself.
