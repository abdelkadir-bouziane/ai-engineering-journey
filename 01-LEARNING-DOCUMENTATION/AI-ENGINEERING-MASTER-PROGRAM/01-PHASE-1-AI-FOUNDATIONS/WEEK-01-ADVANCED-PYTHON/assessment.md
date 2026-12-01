# Week 1 Assessment

| | |
|---|---|
| **Time** | 90 minutes |
| **Points** | 100 (pass: 70) |
| **Allowed** | Your own notes and the official documentation. Not the lessons, not the solutions, not an AI assistant. |
| **Answers** | [07-EXERCISE-SOLUTIONS/WEEK-01/assessment-answers.md](../../07-EXERCISE-SOLUTIONS/WEEK-01/assessment-answers.md) (after you finish) |

Take the assessment in one sitting, as if it were a technical test. Then score yourself honestly with the answer key and the rubric, and record the score in the progress tracker. Every wrong answer points to a section to revise.

---

## Part A: Concepts (10 questions, 2 points each)

Choose one answer per question.

**A1.** Your CI job runs `uv sync --locked` and fails. What is the most likely cause?

- a) The Python version is too old
- b) `uv.lock` is out of date with `pyproject.toml`
- c) A package failed to compile
- d) The virtual environment was committed to Git

**A2.** Which statement about the src layout is correct?

- a) It makes imports faster at runtime
- b) It is required by uv
- c) It forces tests to import the installed package rather than local files
- d) It prevents circular imports

**A3.** In CPython, which approach speeds up 200 concurrent calls to an LLM API most simply?

- a) `multiprocessing` with 200 processes
- b) `asyncio` with a semaphore
- c) A Python `for` loop with `time.sleep` between calls
- d) Free-threaded Python is required

**A4.** What does this print?

```python
def gen():
    yield 1
    yield 2

g = gen()
print(list(g), list(g))
```

- a) `[1, 2] [1, 2]`
- b) `[1, 2] []`
- c) `[] []`
- d) An error

**A5.** A Pydantic model has `count: int`. In default (lax) mode, `Model.model_validate({"count": "7"})`:

- a) raises a `ValidationError`
- b) stores the string `"7"`
- c) stores the integer `7`
- d) stores `None`

**A6.** `a` has shape `(100, 3)` and `b` has shape `(100,)`. What is the shape of `a - b[:, None]`?

- a) `(100, 3)`
- b) `(100, 100)`
- c) `(3, 100)`
- d) An error

**A7.** Which of these returns a view of `x` (shares memory)?

- a) `x[[0, 1]]`
- b) `x[x > 0]`
- c) `x[:, 1:3]`
- d) `x.copy()`

**A8.** In pandas 3, `df["price"][df["price"] < 0] = 0`:

- a) sets negative prices to 0
- b) does nothing to `df` and emits a warning
- c) raises an exception
- d) sets every price to 0

**A9.** A left join of 1,000 orders with a customers table returns 1,180 rows. The most likely cause is:

- a) 180 orders have no matching customer
- b) duplicated customer keys in the customers table
- c) missing values in the orders table
- d) the join type should be inner

**A10.** Satisfaction scores are missing more often for unhappy customers. This missingness is:

- a) missing completely at random
- b) missing at random
- c) missing not at random
- d) structural

---

## Part B: Short Answers (5 questions, 6 points each)

Answer each in 3 to 6 sentences.

**B1.** Explain the difference between declaring `pandas>=3.0` in `pyproject.toml` and having `pandas==3.1.2` in `uv.lock`. Why does a professional project need both?

**B2.** A colleague wants to send the raw text of a language model's answer directly into your database "because we gave the model a JSON schema". Explain the risk and what you would do instead.

**B3.** Explain vectorization: why is a NumPy expression on a million numbers so much faster than a Python loop computing the same result?

**B4.** Your cleaning pipeline uses `pd.to_numeric(column, errors="coerce")`. What can go wrong, and what should the pipeline do to make this safe?

**B5.** You find response times between 200 and 400 minutes that are far above the IQR upper bound. Should you remove them? Justify your answer and describe what you would do.

---

## Part C: Practical Task (50 points, about 50 minutes)

### Context

Your team logs every request made to its LLM provider. The export below is messy. Product managers want a per-model summary: how many requests, how many timed out, typical and tail latency, total cost, token usage and user satisfaction.

```text
request_id,timestamp,model,latency_ms,input_tokens,output_tokens,cost,feedback
r-001,2026-11-02 09:00:01,small-model,820,512,128,$0.0004,up
r-002,2026-11-02 09:00:05,Small-Model ,1340,640,256,$0.0006,
r-003,2026/11/02 09:01:10,large-model,2950,512,300,$0.0081,up
r-004,2026-11-02 09:02:00,LARGE-MODEL,timeout,700,0,$0.0000,down
r-005,2026-11-02 09:02:30,small-model,-5,300,90,$0.0002,up
r-006,2026-11-02 09:03:00,large-model,3410,900,410,$0.0120,down
r-007,2026-11-02 09:03:45,small-model,950,450,150,$0.0004,DOWN
r-008,2026/11/02 09:04:12,small-model,1100,610,200,$0.0005,up
r-008,2026/11/02 09:04:12,small-model,1100,610,200,$0.0005,up
r-009,2026-11-02 09:05:00,large-model,2600,480,260,$0.0068,
r-010,not logged,small-model,780,390,120,$0.0003,up
r-011,2026-11-02 09:06:30,large-model,4100,1200,520,$0.0155,up
r-012,2026-11-02 09:07:00,small-model,1020,520,180,$0.0005,n/a
```

### Requirements

Write a module `llm_logs.py` with:

1. `load(raw: str) -> pd.DataFrame` that reads the CSV text (use `io.StringIO`).
2. `clean(df) -> pd.DataFrame` that:
   - removes duplicate requests (same `request_id`);
   - normalizes model names (`small-model`, `large-model`);
   - parses timestamps in both formats; unparseable values become missing;
   - adds a boolean `timed_out` column (latency `timeout`), and makes `latency_ms` numeric, with timeouts **and impossible values** as missing;
   - parses `cost` into a float column `cost_usd`;
   - normalizes `feedback` to `up`, `down` or missing (anything else is missing).
3. A Pydantic model `ModelSummary` with fields `model`, `requests`, `timeouts`, `p50_latency_ms`, `p95_latency_ms` (both `float | None`), `total_cost_usd`, `total_tokens` (input + output), `thumbs_up_rate` (share of `up` among rated requests, `float | None`), with sensible constraints.
4. `summarize(df) -> list[ModelSummary]`, one summary per model. Use pandas' default quantile method for p50 and p95.
5. At least **five** pytest tests, including one for duplicates, one for the timeout and negative-latency rows, and one checking the full summary of one model.
6. In a short comment or docstring, justify how you treat the negative latency and the `timeout` value, and why `thumbs_up_rate` ignores unrated requests.

### Scoring rubric (50 points)

| Criterion | Points |
|---|---|
| Correct cleaning (duplicates, models, timestamps, latency, cost, feedback) | 15 |
| Correct summaries (all values match the expected results) | 12 |
| `ModelSummary` model with types and constraints | 6 |
| Tests: at least five, meaningful, including edge cases | 10 |
| Code quality: pure functions, type hints, readable, Ruff clean | 4 |
| Justifications of the three decisions | 3 |
