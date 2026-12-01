# Lesson 1.5: NumPy for AI

| | |
|---|---|
| **Week** | 1 - Advanced Python for AI |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Lesson 1.3 |
| **Theory** | Ebook Chapter 3, sections 3.1 to 3.6 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch03-numerical-computing-and-data-manipulation.md#32-the-numpy-array)) |
| **Code** | [`../code/lesson_05_numpy.py`](../code/lesson_05_numpy.py) |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Create arrays, choose dtypes and compute memory usage.
2. Replace Python loops with vectorized operations and aggregations along axes.
3. Select data with slices, boolean masks and fancy indexing, knowing which return views and which return copies.
4. Apply broadcasting deliberately, and detect the shape bugs it can hide.
5. Use matrix multiplication to implement a linear layer and a cosine-similarity search, the core operations of neural networks and vector search.
6. Make random operations reproducible with a seeded generator.

## Concept Recap

A NumPy **ndarray** stores numbers of one **dtype** in a contiguous block of memory, described by a **shape** and **strides**. Operations on whole arrays run in native code: this **vectorization** is typically 10 to more than 100 times faster than Python loops, depending on the operation. **Broadcasting** combines arrays of different shapes by stretching axes of size 1. Every model in this program, from linear regression to transformers, is built from these operations, and PyTorch tensors (Week 3) follow the same rules. Chapter 3 explains the memory model and the broadcasting rules in detail.

| Term | Definition |
|---|---|
| **Shape** | Size of each axis, such as `(1000, 20)` |
| **Axis** | One dimension; aggregations collapse the axis you specify |
| **View** | An array sharing memory with another; modifying it modifies the original |
| **Broadcasting** | Stretching axes of size 1 so that arrays of different shapes combine |
| **Matrix multiplication** (`@`) | Each output element is the dot product of a row of the left matrix and a column of the right one |
| **Cosine similarity** | Dot product of two vectors divided by the product of their lengths; 1 means same direction |

## Step 1: Arrays, dtypes and Memory

```python
import numpy as np

np.set_printoptions(precision=3, suppress=True)

scores = np.array([4, 5, 3, 5])
times = np.array([12.5, 3.0, 45.0, 7.5])
features = np.zeros((1_000_000, 20), dtype=np.float32)

for name, arr in [("scores", scores), ("times", times), ("features", features)]:
    print(f"{name:<9} shape={arr.shape!s:<12} dtype={arr.dtype!s:<8} {arr.nbytes:>12,} bytes")

print("float64 would need", features.astype(np.float64).nbytes // 1_000_000, "MB instead of",
      features.nbytes // 1_000_000, "MB")
```

**Expected output**

```text
scores    shape=(4,)         dtype=int64              32 bytes
times     shape=(4,)         dtype=float64            32 bytes
features  shape=(1000000, 20) dtype=float32    80,000,000 bytes
float64 would need 160 MB instead of 80 MB
```

**How it works**

- NumPy chooses a dtype from the data: integers become `int64`, decimals `float64`.
- `features` holds one million rows of 20 features. In `float32` it needs 80 MB; in `float64` it would need 160 MB. Deep learning uses `float32` (and smaller formats) for exactly this reason.
- `nbytes` is just `number of elements x bytes per element`: memory arithmetic you should be able to do in your head.

## Step 2: Vectorization Instead of Loops

```python
import time
from collections.abc import Callable

rng = np.random.default_rng(seed=0)
response_minutes = rng.lognormal(mean=3.2, sigma=0.8, size=2_000_000)
as_list = response_minutes.tolist()  # the same numbers as a plain Python list


def best_of_3(function: Callable[[], float]) -> float:
    """Fastest of three runs, in seconds: the run least disturbed by other programs."""
    timings = []
    for _ in range(3):
        start = time.perf_counter()
        function()
        timings.append(time.perf_counter() - start)
    return min(timings)


def overtime_loop() -> float:
    total = 0.0
    for value in as_list:
        if value > 60:
            total += value - 60
    return total


def overtime_vectorized() -> float:
    overtime = response_minutes - 60
    return float(overtime[overtime > 0].sum())


def squares_loop() -> float:
    total = 0.0
    for value in as_list:
        total += value * value
    return total


def squares_vectorized() -> float:
    return float(np.dot(response_minutes, response_minutes))


print("same results:", np.isclose(overtime_loop(), overtime_vectorized()),
      np.isclose(squares_loop(), squares_vectorized()))
print("masked sum: vectorized at least 2x faster:",
      best_of_3(overtime_loop) / best_of_3(overtime_vectorized) > 2)
print("sum of squares: vectorized at least 2x faster:",
      best_of_3(squares_loop) / best_of_3(squares_vectorized) > 2)
```

**Expected output**

```text
same results: True True
masked sum: vectorized at least 2x faster: True
sum of squares: vectorized at least 2x faster: True
```

**How it works**

- Both computations exist twice: a Python loop over a list, and a vectorized NumPy version. The first computes "total minutes beyond a 60-minute target"; the second, a sum of squares.
- The vectorized masked sum is several whole-array operations: subtract, build a boolean mask, select, sum. Each is one call into native code, but each also **creates a temporary array** and reads and writes memory. The sum of squares is a **single call** (`np.dot`) to an optimized numerical routine that reads the data once, with no temporaries.
- This is why speed-ups vary so much. On the machine used for this program (December 2026, best of several runs, 2 million values), the masked sum was about **4 times** faster than the list loop, while the sum of squares was about **100 times** faster. Vectorization is always worth it, but how much it gains depends on the operation.
- Iterating **directly over a NumPy array** in a Python loop (`for value in response_minutes:`) is even slower than iterating over a list: each element is first converted to a NumPy scalar object. Measured here, that version of the masked loop took about 90 ms instead of 35 ms, making the vectorized version about 11 times faster. Never loop over NumPy arrays element by element.
- `np.dot` is computed by OpenBLAS, the optimized linear-algebra library shipped with NumPy, which can use **several CPU threads** for large arrays. On an idle machine this is fast (0.15 ms here, versus 0.6 ms with a single thread). But with all 12 cores of the same machine busy with other programs, `np.dot` took about 9 ms: its threads had to compete for the cores, a problem called **thread oversubscription**. Limited to one thread (environment variable `OPENBLAS_NUM_THREADS=1`), it took 0.9 ms under the same load. Production ML services often limit library threads per process for this reason (Weeks 19 and 20).
- Because timings vary with machine load, the lesson prints comparisons against a low threshold (2x) and takes the best of three runs, instead of printing times. Python 3.11 and later run loops considerably faster than older versions, so older tutorials often report larger gaps.
- Use `np.isclose` to compare floats. Summing in a different order gives slightly different rounding, so exact equality can fail.

## Step 3: Axes and Aggregations

```python
# 4 tickets x 3 metrics: first response (min), resolution (h), satisfaction
metrics = np.array([
    [12.0, 2.5, 5.0],
    [45.0, 10.0, 3.0],
    [3.0, 0.5, 5.0],
    [90.0, 30.0, 2.0],
])
print("shape:", metrics.shape)
print("mean per metric (axis=0):", metrics.mean(axis=0))
print("max per ticket  (axis=1):", metrics.max(axis=1))
print("slowest ticket index:", metrics[:, 0].argmax())
print("keepdims shape:", metrics.mean(axis=0, keepdims=True).shape)
```

**Expected output**

```text
shape: (4, 3)
mean per metric (axis=0): [37.5  10.75  3.75]
max per ticket  (axis=1): [12. 45.  5. 90.]
slowest ticket index: 3
keepdims shape: (1, 3)
```

**How it works**

- `axis=0` collapses the rows: you get one value per column. `axis=1` collapses the columns: one value per row. A reliable way to remember: the axis you pass is the one that **disappears** from the shape.
- `argmax` returns the **position** of the maximum, not the value. `argmax`, `argmin` and `argsort` are how you find "which item" in vectorized code.
- `keepdims=True` keeps the collapsed axis with size 1 (`(1, 3)` instead of `(3,)`). This makes the result broadcast correctly against the original array, as the next step shows.

## Step 4: Views, Copies, Masks and Fancy Indexing

```python
data = np.arange(12).reshape(3, 4)
block = data[:2, 1:3]                 # basic slicing: a view
block[0, 0] = 99
print("original changed through the view:\n", data)
print("shares memory:", np.shares_memory(data, block))

selected = data[[0, 2]]               # fancy indexing: a copy
selected[0, 0] = -1
print("original unchanged by the copy:", data[0, 0], "| shares memory:", np.shares_memory(data, selected))

big = data[data > 5]                  # boolean mask: a copy, flattened to 1-D
print("values > 5:", big)

safe = data[:, 0].copy()              # explicit copy when you need independence
safe[:] = 0
print("first column still intact:", data[:, 0])
```

**Expected output**

```text
original changed through the view:
 [[ 0 99  2  3]
 [ 4  5  6  7]
 [ 8  9 10 11]]
shares memory: True
original unchanged by the copy: 0 | shares memory: False
values > 5: [99  6  7  8  9 10 11]
first column still intact: [0 4 8]
```

**How it works**

- Slicing returns a **view**: `block` points into the memory of `data`, so writing to `block` changed `data`. This is fast (nothing is copied) and dangerous if you did not expect it.
- Fancy indexing (a list of positions) and boolean masks return **copies**.
- `np.shares_memory` tells you which one you have. When in doubt, call `.copy()`.
- `reshape` itself returns a view when possible: `np.arange(12).reshape(3, 4)` reuses the same 12 numbers.

## Step 5: Broadcasting, and Its Classic Bug

```python
X = rng.normal(loc=[30.0, 10.0, 4.0], scale=[15.0, 5.0, 1.0], size=(1000, 3))

mean = X.mean(axis=0)                 # shape (3,)
std = X.std(axis=0)                   # shape (3,)
X_std = (X - mean) / std              # (1000, 3) with (3,) -> broadcast on every row
print("after standardization, mean:", X_std.mean(axis=0).round(3), "std:", X_std.std(axis=0).round(3))

predictions = rng.normal(size=1000)         # shape (1000,)
targets = rng.normal(size=(1000, 1))        # shape (1000, 1), e.g. a column from a 2-D table
errors = predictions - targets              # silently broadcasts to (1000, 1000)!
print("intended 1000 errors, got shape:", errors.shape)

errors_fixed = predictions - targets.ravel()  # or targets[:, 0]
assert errors_fixed.shape == predictions.shape, "shape bug"
print("fixed shape:", errors_fixed.shape)
```

**Expected output**

```text
after standardization, mean: [-0.  0.  0.] std: [1. 1. 1.]
intended 1000 errors, got shape: (1000, 1000)
fixed shape: (1000,)
```

**How it works**

- **Standardization** (subtract the mean and divide by the standard deviation of each column) is one of the most common preprocessing steps in ML (Week 2). Broadcasting does it for all rows in one expression: shapes `(1000, 3)` and `(3,)` are aligned from the right, and the missing axis is stretched.
- The second example is the bug of Chapter 3, section 3.5. `(1000,)` minus `(1000, 1)` gives a `(1000, 1000)` matrix: a million differences instead of a thousand, and **no error**. If you then compute a mean, you get a plausible but wrong number. With a million rows, the program runs out of memory instead.
- The defense is cheap: `assert` the shapes you expect at important points. Professional ML code is full of such assertions.

## Step 6: Matrix Multiplication: a Linear Layer

The basic building block of a neural network is a **linear layer**: each output is a weighted sum of the inputs plus a bias. For a whole batch at once, it is one matrix multiplication.

```python
batch_size, n_inputs, n_outputs = 4, 3, 2
inputs = rng.normal(size=(batch_size, n_inputs))     # 4 examples, 3 features each
weights = rng.normal(size=(n_inputs, n_outputs))     # learned parameters
bias = np.zeros(n_outputs)

outputs = inputs @ weights + bias                    # (4, 3) @ (3, 2) -> (4, 2), bias broadcast
print("outputs shape:", outputs.shape)

manual = sum(inputs[0, i] * weights[i, 0] for i in range(n_inputs)) + bias[0]
print("first output computed by hand matches:", np.isclose(manual, outputs[0, 0]))
```

**Expected output**

```text
outputs shape: (4, 2)
first output computed by hand matches: True
```

**How it works**

- The rule of matrix multiplication: `(a, b) @ (b, c) -> (a, c)`. The inner sizes must match (here 3 features), and they disappear.
- Each output element is a **dot product**: the sum of element-wise products of a row of `inputs` and a column of `weights`. The manual check computes one of them in a loop.
- In Week 3, PyTorch's `nn.Linear` does exactly this, and training adjusts `weights` and `bias`. Chapter 4 explains the mathematics.

## Step 7: Cosine Similarity Search (a Preview of Vector Search)

Week 6 represents texts as **embedding vectors**: texts with similar meanings get vectors pointing in similar directions. Finding the most similar documents to a query is then a matrix multiplication followed by a sort.

```python
dimension, n_docs = 8, 6
documents = rng.normal(size=(n_docs, dimension))
query = documents[2] + rng.normal(scale=0.1, size=dimension)   # a query close to document 2


def normalize(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / norms


similarities = normalize(documents) @ normalize(query)          # (6, 8) @ (8,) -> (6,)
top_k = np.argsort(similarities)[::-1][:3]
print("similarities:", similarities.round(3))
print("top 3 documents:", top_k, "scores:", similarities[top_k].round(3))
```

**Expected output**

```text
similarities: [-0.489  0.29   0.996 -0.358 -0.095  0.155]
top 3 documents: [2 1 5] scores: [0.996 0.29  0.155]
```

**How it works**

- **Cosine similarity** measures the angle between vectors, ignoring their length. After dividing each vector by its length (`normalize`), the cosine similarity is simply a dot product.
- One matrix-vector product computes the similarity with **all** documents at once. With a million documents and 768 dimensions, this is still a single vectorized operation, which is why brute-force search is surprisingly practical up to a certain size (Chapter 17).
- `np.argsort` sorts positions by value (ascending); `[::-1]` reverses it; `[:3]` keeps the top 3. Document 2 comes first, as expected. For very large arrays, `np.argpartition` finds the top k without sorting everything.
- `keepdims=True` in `normalize` keeps the norms as a column `(6, 1)` so the division broadcasts per row: Step 3 in action.

## Step 8: Reproducible Randomness and a Train/Test Split

```python
def split_indices(n: int, test_fraction: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    generator = np.random.default_rng(seed)
    shuffled = generator.permutation(n)
    n_test = int(n * test_fraction)
    return shuffled[n_test:], shuffled[:n_test]


train_a, test_a = split_indices(10, 0.3, seed=42)
train_b, test_b = split_indices(10, 0.3, seed=42)
train_c, test_c = split_indices(10, 0.3, seed=7)
print("test indices, seed 42:", test_a, "| again:", test_b, "| seed 7:", test_c)
print("same seed, same split:", np.array_equal(test_a, test_b))
print("no overlap:", np.intersect1d(train_a, test_a).size == 0)
```

**Expected output**

```text
test indices, seed 42: [5 6 0] | again: [5 6 0] | seed 7: [8 0 7]
same seed, same split: True
no overlap: True
```

**How it works**

- `np.random.default_rng(seed)` creates an independent generator. The same seed always produces the same permutation, so an experiment can be reproduced exactly.
- Passing the seed (or the generator) explicitly is better than a global `np.random.seed()`: each component's randomness is visible and independent.
- This function is a minimal version of what scikit-learn's `train_test_split` does (Week 2). Checking that train and test sets do not overlap is a basic sanity check against data leakage.

## Step 9: NumPy on Real Data

```python
import pandas as pd

minutes = pd.read_csv("data/support_tickets.csv")["first_response_minutes"].to_numpy()
p50, p90, p99 = np.percentile(minutes, [50, 90, 99])
print(f"n={minutes.size}  mean={minutes.mean():.1f}  median={p50:.1f}  p90={p90:.1f}  p99={p99:.1f}")

q1, q3 = np.percentile(minutes, [25, 75])
upper = q3 + 1.5 * (q3 - q1)
print(f"IQR rule: values above {upper:.1f} min are outliers -> {(minutes > upper).sum()} tickets")

log_minutes = np.log1p(minutes)
print(f"skew check: mean/median before={minutes.mean() / p50:.2f}, after log={log_minutes.mean() / np.median(log_minutes):.2f}")
```

**Expected output**

```text
n=2000  mean=41.4  median=28.5  p90=85.7  p99=216.1
IQR rule: values above 106.8 min are outliers -> 130 tickets
skew check: mean/median before=1.45, after log=1.00
```

**How it works**

- `to_numpy()` gives you the NumPy array behind a pandas column (Lesson 1.6 covers pandas).
- The mean is well above the median: response times are **skewed** (Chapter 3, section 3.10). This is why percentiles (p50, p90, p99) describe them better, and why Part IV measures latency with percentiles.
- The IQR rule (Chapter 3, section 3.9) flags unusually slow tickets; they are not necessarily errors.
- `np.log1p` (the logarithm of 1 + x) compresses the long tail. After the transformation, mean and median are much closer. Many ML models work better with such transformed features (Week 2).

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Looping over array elements in Python | Code is roughly 10-100x slower than necessary | Express the computation with array operations and masks |
| Modifying a slice that you thought was a copy | The original data changes mysteriously | `.copy()` when you need an independent array; check with `np.shares_memory` |
| Combining shapes `(n,)` and `(n, 1)` | A huge `(n, n)` result, or a wrong but plausible number | Assert shapes; use `.ravel()` or `[:, 0]` |
| Wrong `axis` in an aggregation | Means per row instead of per column | Remember: the axis you pass disappears from the shape |
| Using `==` on floats | Equality fails after harmless rounding | `np.isclose` / `np.allclose` |
| Global `np.random.seed` in library code | Hidden coupling between components; irreproducible runs | Pass a `default_rng(seed)` generator explicitly |
| `float64` everywhere for large data | Twice the memory needed | `float32` for large feature matrices and deep learning |

## Best Practices

- Write the expected shape in a comment next to every important array: `# (batch, features)`.
- Assert shapes at function boundaries.
- Vectorize first; profile before optimizing anything else.
- Prefer `keepdims=True` when an aggregated result must be combined with the original array.
- Seed every source of randomness and record the seed with your results.

## Real-World Use Cases

- **Feature preprocessing:** standardizing millions of rows with broadcasting before training a model (Week 2).
- **Neural networks:** every layer is a matrix multiplication plus a bias and an activation (Week 3).
- **Vector search:** normalizing embeddings and computing similarities against a whole collection (Week 6).
- **Evaluation:** computing metrics over thousands of predictions at once (Week 13).

## Knowledge Check

1. **KC 1.5.1** An array has shape `(64, 10)`. What are the shapes of `a.sum(axis=0)`, `a.sum(axis=1)` and `a.sum(axis=0, keepdims=True)`?
2. **KC 1.5.2** Which of these return a view: `a[2:5]`, `a[[2, 3, 4]]`, `a[a > 0]`, `a.reshape(-1)`?
3. **KC 1.5.3** What is the shape of `(32, 768) @ (768, 10)`? What is the shape of `(32, 768) @ (10, 768)`?
4. **KC 1.5.4** Why does normalizing vectors turn cosine similarity into a plain dot product?
5. **KC 1.5.5** You subtract an array of shape `(500,)` from one of shape `(500, 1)`. What happens, and how do you prevent it?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md)

## Further Reading

- [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html) - official introduction with diagrams of axes and shapes.
- [NumPy: Broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html) - the rules, with pictures.
- [NumPy: Copies and views](https://numpy.org/doc/stable/user/basics.copies.html) - exactly which operations copy.

> **Verification note:** every code block was executed on 2026-12-01 with NumPy 2.5.5 and pandas 3.1.2; the outputs shown are the real outputs.
