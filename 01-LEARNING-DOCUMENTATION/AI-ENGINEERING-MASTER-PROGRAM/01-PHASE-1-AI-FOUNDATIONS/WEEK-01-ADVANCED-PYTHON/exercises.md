# Week 1 Exercises

Exercises are grouped by lesson. The five **Core** exercises (1.1.1, 1.2.2, 1.3.2, 1.4.1, 1.5.1, about 2 h 20 min in total) are required: one per major skill of the week. pandas, cleaning and charts are practiced intensively in the mini-project and the assignment, so their exercises are **Stretch**: do them in the 24-hour version of the week, or later as revision. Work in `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/exercises/`, using the week's environment (copy of `code/`, see [code/README.md](code/README.md)).

Rules: try each exercise for at least 20-30 minutes before opening a hint; open hints one at a time; compare with the [solutions](../../07-EXERCISE-SOLUTIONS/WEEK-01/exercise-solutions.md) only after you have a working answer or are truly stuck.

---

## Lesson 1.1: Environments and Dependencies

### Exercise 1.1.1: A Reproducible Environment · Core · 20 min

**Goal:** prove that you can rebuild an environment exactly from the lockfile.

1. Create a project `env-lab` with uv and Python 3.13.
2. Add `httpx` as a dependency and `pytest` as a development dependency.
3. Write down how many packages `uv.lock` contains (count the `[[package]]` entries) and the exact version of `httpx`.
4. Delete the `.venv` folder, then recreate the environment with `uv sync --locked`.
5. Export a `requirements.txt` without development dependencies.

**Acceptance criteria:** `uv run python -c "import httpx; print(httpx.__version__)"` prints the same version before and after deleting `.venv`; `requirements.txt` does not contain `pytest`.

<details>
<summary>Hint</summary>

`grep -c '^\[\[package\]\]' uv.lock` counts the packages. Look at Step 7 of Lesson 1.1 for the export command.

</details>

### Exercise 1.1.2: Classic Tools, Same Result · Stretch · 20 min

**Goal:** be fluent with `venv` and `pip` too.

In a new folder, create a virtual environment with `python3.13 -m venv .venv` (or `uv venv --python 3.13`), install the `requirements.txt` from Exercise 1.1.1 with pip, and compare the output of `python -m pip freeze` with `uv pip freeze` run in `env-lab`.

**Acceptance criteria:** you can explain every difference between the two lists (there may be none, except the local project itself).

---

## Lesson 1.2: Project Structure and Tooling

Use your copy of the `ticket-insights` project.

### Exercise 1.2.1: Hide Small Groups · Stretch · 40 min

**Goal:** add a feature to a structured project without breaking its design.

Add an option `--min-tickets N` (default 1) to `ticket-insights report`: groups with fewer than N tickets are not printed, but the `ALL` row is always printed. A value below 1 is a usage error (exit code 2, message on standard error).

**Acceptance criteria:**

- A parametrized test with the `csv_file` fixture checks that `--min-tickets 1` prints `chat`, `email`, `ALL`, and that `--min-tickets 2` prints only `ALL`.
- A test checks that `--min-tickets 0` returns exit code 2.
- `ruff check`, `mypy src tests` and `pytest` pass.

<details>
<summary>Hint</summary>

The filtering belongs in the CLI (it is presentation), not in `group_by` (which should stay a general function). Use `argparse`'s `type=int`.

</details>

### Exercise 1.2.2: A p90 Metric · Core · 30 min

**Goal:** add a pure function with complete tests.

Add `p90_first_response(tickets) -> float | None` to `metrics.py` and show it as a new column of the report. Use the standard library (`statistics.quantiles`).

**Acceptance criteria:** tests cover an empty list (`None`), a single ticket (its own value), and the values 1 to 10 (expected 9.1 with the inclusive method).

<details>
<summary>Hint</summary>

`statistics.quantiles(values, n=10, method="inclusive")` returns the 9 cut points between deciles; the last one is the 90th percentile. It needs at least two values.

</details>

### Exercise 1.2.3: JSON Output · Stretch · 30 min

Add `--format {table,json}` to the report. The JSON output is a list of objects `{"group": ..., "tickets": ..., "median_first_response": ..., "satisfied_share": ...}`. Test it by parsing the output with `json.loads`.

---

## Lesson 1.3: Advanced Python Features

### Exercise 1.3.1: A Timing Decorator · Stretch · 30 min

**Goal:** write a correct, typed decorator.

Write a decorator `@timed` that logs the duration of each call at `DEBUG` level with the message `"<function name> took <ms> ms"`. It must keep the function's name and docstring, and log even when the function raises.

**Acceptance criteria:** a test with pytest's `caplog` fixture checks the log message; `add.__name__ == "add"`; with `mypy --strict`, calling the decorated function with wrong argument types is still reported (the decorator preserves the signature).

<details>
<summary>Hint 1</summary>

Use `try` / `finally` inside the wrapper so the duration is logged even after an exception.

</details>

<details>
<summary>Hint 2</summary>

To preserve the signature for type checkers, type the decorator with `ParamSpec`: `def timed(func: Callable[P, R]) -> Callable[P, R]` and `def wrapper(*args: P.args, **kwargs: P.kwargs) -> R`.

</details>

### Exercise 1.3.2: Concurrent Classification · Core · 35 min

**Goal:** run many simulated model calls concurrently with a limit.

Define an async protocol `AsyncLLMClient` with a method `async def classify(self, text: str) -> str`, a fake implementation that sleeps 0.05 seconds per call and records the maximum number of simultaneous calls, and a function:

```python
async def classify_many(texts: Sequence[str], client: AsyncLLMClient, max_concurrency: int = 5) -> list[str]: ...
```

**Acceptance criteria:** with 10 texts and `max_concurrency=5`, results are in the same order as the inputs, the fake client never sees more than 5 calls at once (and does see 5), and the total time is about 0.1 seconds (two waves), not 0.5.

<details>
<summary>Hint</summary>

`asyncio.gather` returns results in the order of the coroutines passed to it, whatever the completion order. Combine it with an `asyncio.Semaphore`, as in Lesson 1.3, Step 6.

</details>

### Exercise 1.3.3: Sliding Windows · Stretch · 30 min

Write a generator `sliding_windows(items, size, overlap)` that yields lists of `size` items, consecutive windows sharing `overlap` items, the last window always ending at the last item. Raise `ValueError` if `overlap >= size` or `size <= 0`. This is the exact algorithm of fixed-size chunking in RAG (Week 7).

**Acceptance criteria:** for `list(range(10))`: size 4, overlap 1 gives `[[0,1,2,3],[3,4,5,6],[6,7,8,9]]`; size 5, overlap 0 gives two windows; size 20 gives one window with all items.

---

## Lesson 1.4: Pydantic

### Exercise 1.4.1: A Refund Request Model · Core · 25 min

**Goal:** encode business rules declaratively.

Create `RefundRequest` with: `ticket_id` (pattern `T-<digits>`), `amount` (greater than 0, at most 10,000), `currency` (`EUR` or `USD`), `reason` (at least 10 characters), `manager_approved` (default `False`). Rule: refunds above 500 require `manager_approved=True`.

**Acceptance criteria:** this request is valid: `{"ticket_id": "T-12", "amount": 49.9, "currency": "EUR", "reason": "Charged twice for March"}`. Each of these changes makes it invalid: amount 0; amount 20,000 even with approval; currency `GBP`; reason `too short`; ticket id `12`; amount 900 without approval. Amount 900 with approval is valid. Write one parametrized test for the invalid cases.

<details>
<summary>Hint</summary>

Field constraints (`gt`, `le`, `pattern`, `min_length`) handle each field; the rule involving two fields belongs in a `@model_validator(mode="after")`.

</details>

### Exercise 1.4.2: Validating Model Replies · Stretch · 25 min

Extend the `TicketTriage` model of Lesson 1.4 with `language` (two lowercase letters, such as `en`) and `confidence` (between 0 and 1), both with descriptions. Write `check_replies(replies: list[str]) -> list[str]` that returns `"valid"` or `"invalid: <sorted failing fields>"` for each JSON string.

**Acceptance criteria:** for a fully valid reply, a reply with `"language": "English", "confidence": 1.4`, and a reply with an unknown category and missing fields, the results are `"valid"`, `"invalid: confidence, language"` and `"invalid: category, confidence, language"`. Print the JSON Schema and check that your descriptions appear in it.

### Exercise 1.4.3: Nested Settings · Stretch · 20 min

Create `LLMSettings` (model name, temperature) and `AppSettings(BaseSettings)` with an `environment` field (`dev`, `staging` or `prod`) and an `llm: LLMSettings` field, configured so that the environment variable `APP_LLM__MODEL` sets `settings.llm.model`. Test it with pytest's `monkeypatch.setenv`.

---

## Lesson 1.5: NumPy

### Exercise 1.5.1: Vectorized Top-k Search · Core · 30 min

**Goal:** the core of vector search, without any Python loop over data.

```python
def top_k_similar(queries: np.ndarray, docs: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """queries (q, d), docs (n, d) -> indices (q, k) and cosine scores (q, k), best first."""
```

**Acceptance criteria:** no `for` loop over queries or documents; results equal a brute-force double loop on random data (7 queries, 50 documents, 16 dimensions); a `ValueError` for incompatible shapes.

<details>
<summary>Hint 1</summary>

Normalize the rows of both matrices, then one matrix product gives all scores: `(q, d) @ (d, n) -> (q, n)`.

</details>

<details>
<summary>Hint 2</summary>

`np.argpartition(-scores, k - 1, axis=1)[:, :k]` finds the k best per row without sorting everything; then sort those k with `np.argsort` and gather values with `np.take_along_axis`.

</details>

### Exercise 1.5.2: Scaling Without Division by Zero · Stretch · 20 min

Write `min_max_scale(x)` (each column to [0, 1]) and `standardize(x)` (each column to mean 0, standard deviation 1). A constant column must become all zeros, without warnings.

**Acceptance criteria:** `[[1, 5], [3, 5], [5, 5]]` is scaled to `[[0, 0], [0.5, 0], [1, 0]]`.

### Exercise 1.5.3: One-Hot and Confusion Matrix · Stretch · 25 min

Write `one_hot(labels, n_classes)` using broadcasting only, and `confusion_matrix(y_true, y_pred, n_classes)` using `np.add.at`. You will use both in Week 2.

---

## Lesson 1.6: Pandas

### Exercise 1.6.1: Five Business Questions · Stretch · 45 min

Using `data/support_tickets.csv`, write one function per question and print the answers:

- (a) Which agent has the lowest median first response, among agents with at least 100 tickets?
- (b) What share of tickets is urgent, for each plan?
- (c) Which weekday and hour have the slowest median first response, among slots with at least 20 tickets?
- (d) What is the total refund amount of billing tickets per country, largest first?
- (e) What is the mean satisfaction of each complete week, and its change from the previous week?

**Acceptance criteria:** each answer comes from a function that takes the DataFrame and returns a Series or DataFrame; minimum-size conditions are applied; the incomplete last week is excluded in (e).

<details>
<summary>Hint</summary>

(a) and (c): aggregate `count` and `median` together with `.agg(["count", "median"])`, filter on the count, then sort. (e): `resample("W-SUN")`, then remove weeks whose end date is after the last ticket (Lesson 1.8, Step 5).

</details>

### Exercise 1.6.2: A Customer Table · Stretch · 30 min

Build a table with one row per customer: number of tickets, first and last ticket dates, share of slow first responses (over 60 minutes), mean satisfaction, and a segment (`occasional` for 1-2 tickets, `regular` for 3-5, `heavy` for more). Check that the sum of tickets equals the number of rows of the ticket table.

---

## Lesson 1.7: Data Cleaning

### Exercise 1.7.1: Test the Cleaning Functions · Stretch · 30 min

Move the cleaning functions of Lesson 1.7 into a module `cleaning.py` (replace `print` with `logging`), and write tests for: `parse_money` (three representative values), the channel normalization (an unknown value such as `"SMS "` must raise an error that names it), `to_snake_case`, and the full pipeline on the raw export (2,000 unique tickets, only the 4 known channels).

### Exercise 1.7.2: A New, Messier Export · Stretch · 35 min

**Goal:** adapt a pipeline to new data deliberately, not by guessing.

In a test, take the first 200 rows of the raw export and modify them: 10 rows get the channel `SMS`, 10 rows get the date `05/02/2026 09:00` (meaning 5 February, day first), 5 rows get the satisfaction `N/A`.

1. Show that the existing pipeline **fails** on the new channel, with a clear message.
2. Make the pipeline configurable so that the caller can declare `sms` as a new allowed channel and declare explicit date formats tried in order.
3. Show that with this configuration, the 10 SMS tickets are kept and the 10 dates are parsed as 5 February, not 2 May.

<details>
<summary>Hint</summary>

Add parameters `channels` and `date_formats` to `clean_tickets`, and pass them to the relevant steps with `pipe(function, argument)`. For dates, see the `parse_datetime` strategy of the mini-project: try each format only on the values still missing.

</details>

### Exercise 1.7.3: Pandas Checks versus Pydantic Rows · Stretch · 25 min

Validate the cleaned data twice: with the vectorized checks of Lesson 1.7, Step 8, and with a Pydantic model applied row by row. Measure both with `time.perf_counter()`. Explain when each approach is appropriate.

---

## Lesson 1.8: Visualization

### Exercise 1.8.1: Is One Channel Worse? · Stretch · 30 min

Create a chart that answers: "Which channel has the lowest satisfaction, and is the difference meaningful?" Show the mean satisfaction per channel with an approximate 95% confidence interval (`1.96 * std / sqrt(n)`), annotate the number of rated tickets, and write a title that states your conclusion.

<details>
<summary>Hint</summary>

`ax.errorbar(means, channels, xerr=ci95, fmt="o", capsize=4)` draws dots with horizontal error bars. If intervals overlap widely, say so: "no channel is clearly worse" is a valid and useful finding.

</details>

### Exercise 1.8.2: Fix a Bad Chart · Stretch · 20 min

This code produces a chart with at least five problems. List them, then write a corrected version.

```python
shares = tickets["category"].value_counts()
plt.pie(shares, labels=shares.index, colors=["red", "green", "blue", "yellow", "purple"],
        startangle=90, explode=[0.1] * 5)
plt.title("Categories")
plt.savefig("categories.png")
```

### Exercise 1.8.3: A Clean EDA Notebook · Stretch · 40 min

Create a notebook in your labs folder that imports `clean_tickets` from your `cleaning.py` (with `%autoreload 2`), cleans the raw export, and presents three charts with one-sentence conclusions. Install `nbstripout` for the repository and verify that *Restart and Run All* succeeds.
