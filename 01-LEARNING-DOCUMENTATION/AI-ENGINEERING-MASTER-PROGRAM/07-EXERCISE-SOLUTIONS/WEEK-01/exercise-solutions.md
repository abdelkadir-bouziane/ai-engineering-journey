# Week 1 Exercise Solutions

> Try each exercise before reading its solution. After reading a solution, close this file and rewrite your answer from memory.

The solution code of every Core exercise, and of most Stretch exercises, is tested (Stretch answers that describe an approach say so). The modules are in [code/exercises/](code/exercises/) (run `pytest` there, with the week's environment: 28 tests) and the extended `ticket-insights` project is in [code/ticket-insights-exercises/](code/ticket-insights-exercises/README.md) (20 tests, Ruff and mypy strict clean).

```bash
cd 07-EXERCISE-SOLUTIONS/WEEK-01/code/exercises
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-01-ADVANCED-PYTHON/code" pytest
```

---

## Lesson 1.1

### Exercise 1.1.1: A Reproducible Environment

```bash
uv init --python 3.13 env-lab && cd env-lab
uv add httpx
uv add --dev pytest
grep -c '^\[\[package\]\]' uv.lock                 # 14 on 2026-12-01
rm -rf .venv && uv sync --locked
uv run python -c "import httpx; print(httpx.__version__)"   # 0.29.0, before and after
uv export --format requirements.txt --no-dev --no-hashes > requirements.txt
```

**Explanation.** You added two packages, yet the lockfile contains 14 entries: the project itself, `httpx` and its dependencies (`anyio`, `certifi`, `h11`, `httpcore`, `idna`, `typing-extensions`), and `pytest` with its own dependencies. The lockfile pins all of them. Deleting `.venv` loses nothing, because the environment is fully described by `pyproject.toml` + `uv.lock` + `.python-version`. The exported `requirements.txt` contains only runtime packages because of `--no-dev`.

**Common wrong answers.** Running `uv sync` without `--locked` also works here, but in CI you want `--locked` so that an outdated lockfile fails instead of being silently updated. Committing `.venv` "to be safe" is never the answer.

### Exercise 1.1.2: Classic Tools, Same Result

```bash
cd env-lab
uv export --format requirements.txt --no-dev --no-hashes --no-emit-project > ../requirements-runtime.txt
cd .. && mkdir pip-lab && cd pip-lab
uv venv --seed --python 3.13 .venv   # --seed installs pip; or: python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r ../requirements-runtime.txt
python -m pip freeze
```

**Expected output** (2026-12-01):

```text
anyio==4.16.0
certifi==2026.11.20
h11==0.16.0
httpcore==1.0.9
httpx==0.29.0
idna==3.20
typing_extensions==4.16.0
```

Exactly the locked runtime versions. Three details to be able to explain: the default export contains a `-e .` line that installs the `env-lab` project itself, which fails from another folder, hence `--no-emit-project`; `uv pip freeze` in `env-lab` also lists `pytest` and its dependencies, because the development group is installed there; and a `uv venv` environment contains no `pip` unless created with `--seed`. (Package names may differ in spelling, `typing-extensions` versus `typing_extensions`: both refer to the same package, because Python normalizes package names.)

---

## Lesson 1.2

### Exercise 1.2.1: Hide Small Groups

The option is a presentation concern, so it lives in `cli.py`; `group_by` stays general.

```python
report.add_argument(
    "--min-tickets",
    type=int,
    default=1,
    help="hide groups with fewer tickets than this (the ALL row is always shown)",
)
...
if args.min_tickets < 1:
    print("--min-tickets must be at least 1", file=sys.stderr)
    return 2
for name, tickets in groups.items():
    if len(tickets) >= args.min_tickets:
        print(format_row(name, tickets, settings.satisfaction_threshold))
```

Tests:

```python
@pytest.mark.parametrize(
    ("min_tickets", "expected_groups"),
    [(1, ["chat", "email", "ALL"]), (2, ["ALL"]), (5, ["ALL"])],
)
def test_min_tickets_hides_small_groups(
    csv_file: Path, capsys: pytest.CaptureFixture[str], min_tickets: int, expected_groups: list[str]
) -> None:
    assert main(["report", str(csv_file), "--min-tickets", str(min_tickets)]) == 0
    lines = capsys.readouterr().out.splitlines()[1:]
    assert [line.split()[0] for line in lines] == expected_groups


def test_min_tickets_must_be_positive(csv_file: Path) -> None:
    assert main(["report", str(csv_file), "--min-tickets", "0"]) == 2
```

**Why exit code 2:** by convention, 2 means "incorrect usage" (argparse itself uses it), distinct from 1 for runtime errors such as a missing file. A good alternative is a custom `argparse` type that rejects values below 1, so argparse prints the error and exits with 2 for you.

### Exercise 1.2.2: A p90 Metric

```python
def p90_first_response(tickets: Iterable[Ticket]) -> float | None:
    """90th percentile of first-response times, or None if there are no tickets."""
    values = sorted(t.first_response_minutes for t in tickets)
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    return statistics.quantiles(values, n=10, method="inclusive")[-1]
```

```python
@pytest.mark.parametrize(
    ("minutes", "expected"),
    [([], None), ([7.0], 7.0), ([float(m) for m in range(1, 11)], 9.1)],
)
def test_p90_first_response(minutes: list[float], expected: float | None) -> None:
    tickets = [make_ticket(minutes=m) for m in minutes]
    result = p90_first_response(tickets)
    assert result == (pytest.approx(expected) if expected is not None else None)
```

The report on the sample data, grouped by category with `--min-tickets 4`:

```text
category   tickets median 1st resp      p90  satisfied
account          7           39.0    107.5        25%
billing          5           56.6     90.8        50%
technical        4           70.8     91.4        75%
ALL             20           57.9    100.5        62%
```

**Discussion.** Percentiles can be defined in several slightly different ways (inclusive, exclusive, interpolated). NumPy's default, pandas' default and `statistics.quantiles` can give different values on small samples. Pick one definition, document it and test it. With only 4 to 7 tickets per group, a p90 is barely meaningful, which is exactly why Exercise 1.2.1's `--min-tickets` option is useful.

### Exercise 1.2.3: JSON Output (approach)

Build the rows as dictionaries in one function, and render them either as the table or with `json.dumps(rows, indent=2)`. The important design point is to separate **computing** the report (a list of dictionaries, easy to test) from **rendering** it (table or JSON). Test the JSON version by parsing it:

```python
assert main(["report", str(csv_file), "--format", "json"]) == 0
rows = json.loads(capsys.readouterr().out)
assert rows[-1]["group"] == "ALL" and rows[-1]["tickets"] == 2
```

Use `None` (JSON `null`) for missing metrics, never `"-"` or `0`: consumers of JSON need real types.

---

## Lesson 1.3

### Exercise 1.3.1: A Timing Decorator

```python
P = ParamSpec("P")
R = TypeVar("R")


def timed(func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.debug("%s took %.1f ms", func.__qualname__, elapsed_ms)

    return wrapper
```

```python
def test_timed_logs_and_keeps_metadata(caplog: pytest.LogCaptureFixture) -> None:
    @timed
    def add(a: int, b: int) -> int:
        """Add two numbers."""
        return a + b

    with caplog.at_level(logging.DEBUG):
        assert add(2, 3) == 5
    assert add.__name__ == "add" and add.__doc__ == "Add two numbers."
    assert "took" in caplog.text
```

**Key points.** `finally` logs even when the function raises, and the exception still propagates. `ParamSpec` tells type checkers that the wrapper has exactly the same parameters as the original function, so `add("a", 3)` is still a type error. Using `Callable[..., Any]` (as in the lesson's simpler retry decorator) works at runtime but loses this checking. `__qualname__` includes the class name for methods (`Client.complete`).

### Exercise 1.3.2: Concurrent Classification

```python
class AsyncLLMClient(Protocol):
    async def classify(self, text: str) -> str: ...


async def classify_many(
    texts: Sequence[str], client: AsyncLLMClient, max_concurrency: int = 5
) -> list[str]:
    if max_concurrency < 1:
        raise ValueError("max_concurrency must be at least 1")
    semaphore = asyncio.Semaphore(max_concurrency)

    async def one(text: str) -> str:
        async with semaphore:
            return await client.classify(text)

    return list(await asyncio.gather(*(one(t) for t in texts)))
```

The fake client increments a counter on entry and decrements it in `finally`, keeping the maximum. The test asserts `max_in_flight == 5`, results in input order, and a duration between 0.09 and 0.3 seconds: two waves of 0.05 seconds. The upper bound is generous on purpose: timing tests must tolerate slow CI machines, otherwise they fail randomly ("flaky tests").

**Common mistake:** creating the semaphore at module level. A semaphore belongs to the event loop that uses it; create it inside the coroutine (or per client) instead.

### Exercise 1.3.3: Sliding Windows

```python
def sliding_windows(items: Sequence[T], size: int, overlap: int) -> Iterator[list[T]]:
    if size <= 0:
        raise ValueError("size must be positive")
    if not 0 <= overlap < size:
        raise ValueError("overlap must be >= 0 and smaller than size")
    if not items:
        return
    step = size - overlap
    start = 0
    while True:
        end = min(start + size, len(items))
        yield list(items[start:end])
        if end == len(items):
            return
        start += step
```

Note that the validation runs only when the generator is first iterated, not when it is called: generator functions execute nothing until the first `next()`. The test therefore wraps the call in `list(...)` inside `pytest.raises`. If you need errors at call time, split into a normal function that validates and returns an inner generator.

---

## Lesson 1.4

### Exercise 1.4.1: A Refund Request Model

```python
class RefundRequest(BaseModel):
    ticket_id: str = Field(pattern=r"^T-\d+$")
    amount: float = Field(gt=0, le=10_000)
    currency: Literal["EUR", "USD"]
    reason: str = Field(min_length=10)
    manager_approved: bool = False

    @model_validator(mode="after")
    def large_refunds_need_approval(self) -> Self:
        if self.amount > 500 and not self.manager_approved:
            raise ValueError("refunds above 500 require manager approval")
        return self
```

The invalid cases are tested with one parametrized test that merges each change into a valid base dictionary (`GOOD_REFUND | changes`). This "valid base plus one change" pattern guarantees that each case fails for exactly the reason you intend.

**Real-world connection.** This is the shape of the approval rules you will enforce in the agents of Weeks 9-12: an agent proposes a refund, Pydantic validates it, and amounts above a threshold require human approval before any money moves.

### Exercise 1.4.2: Validating Model Replies

```python
class TicketTriage(BaseModel):
    ...  # fields of Lesson 1.4
    language: str = Field(pattern=r"^[a-z]{2}$", description="ISO 639-1 code, e.g. 'en', 'fr'")
    confidence: float = Field(ge=0, le=1, description="Model confidence between 0 and 1")


def check_replies(replies: list[str]) -> list[str]:
    results = []
    for reply in replies:
        try:
            TicketTriage.model_validate_json(reply)
            results.append("valid")
        except ValidationError as error:
            fields = sorted({str(d["loc"][0]) for d in error.errors() if d["loc"]})
            results.append("invalid: " + ", ".join(fields))
    return results
```

The third reply produces `invalid: category, confidence, language`: an invalid category and two **missing** fields (`needs_human` was present). Missing and invalid fields are both reported, with different error types (`missing` versus `literal_error`).

### Exercise 1.4.3: Nested Settings

```python
class LLMSettings(BaseModel):
    model: str = "small-model"
    temperature: float = Field(default=0.0, ge=0, le=2)


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_nested_delimiter="__")

    environment: Literal["dev", "staging", "prod"] = "dev"
    llm: LLMSettings = LLMSettings()
```

`APP_LLM__MODEL=bigger-model` sets `settings.llm.model`. The test uses `monkeypatch.setenv`, which restores the environment automatically after the test: never modify `os.environ` directly in tests.

---

## Lesson 1.5

### Exercise 1.5.1: Vectorized Top-k Search

```python
def top_k_similar(queries, docs, k):
    if queries.ndim != 2 or docs.ndim != 2 or queries.shape[1] != docs.shape[1]:
        raise ValueError(f"incompatible shapes {queries.shape} and {docs.shape}")
    k = min(k, docs.shape[0])
    q = queries / np.linalg.norm(queries, axis=1, keepdims=True)
    d = docs / np.linalg.norm(docs, axis=1, keepdims=True)
    scores = q @ d.T                                              # (q, n)
    candidates = np.argpartition(-scores, k - 1, axis=1)[:, :k]   # unordered top k
    candidate_scores = np.take_along_axis(scores, candidates, axis=1)
    order = np.argsort(-candidate_scores, axis=1)                 # sort only k items
    indices = np.take_along_axis(candidates, order, axis=1)
    return indices, np.take_along_axis(scores, indices, axis=1)
```

**Why `argpartition`:** sorting all n scores costs O(n log n) per query; partitioning finds the k best in O(n), and sorting k items is negligible. With a million documents and k = 10, the difference is large. `take_along_axis` gathers values row by row using index arrays, the vectorized replacement for a loop over queries. Real vector databases (Week 6) avoid even computing all scores, using approximate indexes.

### Exercise 1.5.2: Scaling Without Division by Zero

```python
def min_max_scale(x):
    low, high = x.min(axis=0), x.max(axis=0)
    span = np.where(high > low, high - low, 1.0)
    return (x - low) / span


def standardize(x):
    std = x.std(axis=0)
    return (x - x.mean(axis=0)) / np.where(std > 0, std, 1.0)
```

For a constant column, `x - low` is already zero, so dividing by 1 instead of 0 gives zeros without warnings. In Week 2, scikit-learn's `MinMaxScaler` and `StandardScaler` handle this case the same way, and are **fitted on training data only**.

### Exercise 1.5.3: One-Hot and Confusion Matrix

```python
def one_hot(labels, n_classes):
    return (labels[:, None] == np.arange(n_classes)[None, :]).astype(np.float64)


def confusion_matrix(y_true, y_pred, n_classes):
    matrix = np.zeros((n_classes, n_classes), dtype=np.int64)
    np.add.at(matrix, (y_true, y_pred), 1)
    return matrix
```

Broadcasting compares a column `(n, 1)` with a row `(1, c)` to produce `(n, c)` booleans. `np.add.at` is needed because `matrix[y_true, y_pred] += 1` would count repeated index pairs only **once** (buffered assignment): a subtle bug that silently undercounts.

---

## Lesson 1.6

### Exercise 1.6.1: Five Business Questions

```python
def best_agent(tickets, min_tickets=100):
    stats = tickets.groupby("agent_id")["first_response_minutes"].agg(["count", "median"])
    return stats[stats["count"] >= min_tickets].sort_values("median").iloc[0]


def slowest_slot(tickets, min_tickets=20):
    slots = (
        tickets.assign(weekday=tickets["created_at"].dt.day_name(), hour=tickets["created_at"].dt.hour)
        .groupby(["weekday", "hour"])["first_response_minutes"]
        .agg(["count", "median"])
    )
    return slots[slots["count"] >= min_tickets].sort_values("median", ascending=False).iloc[0]


def weekly_satisfaction_change(tickets):
    weekly = tickets.set_index("created_at").resample("W-SUN")["satisfaction"].agg(["mean", "count"])
    weekly = weekly[weekly.index <= tickets["created_at"].max()]   # complete weeks only
    return weekly.assign(change=weekly["mean"].diff()).round(3)
```

Answers on the Week 1 data:

```text
(a) A03 {'count': 143.0, 'median': 25.9}
(b) {'enterprise': 0.037, 'free': 0.048, 'pro': 0.058}
(c) Monday 12:00 {'count': 21.0, 'median': 37.1}
(d) {'FR': 2694.89, 'DE': 2113.09, 'US': 1823.77}
(e) first weeks: 4.024 (n=82), 3.952 (-0.072), 4.121 (+0.169), 4.077 (-0.045)
```

**Interpretation matters as much as code.** The minimum-size filters protect against noise: without them, a slot with 2 tickets could "win" (c). The weekly satisfaction changes in (e) are based on 80 to 110 rated tickets per week; changes of about 0.1 are within normal noise, so they do not justify any conclusion without a test of significance (Week 2 and Week 13 revisit this).

### Exercise 1.6.2: A Customer Table

```python
customers = tickets.groupby("customer_id").agg(
    tickets=("ticket_id", "count"),
    first_ticket=("created_at", "min"),
    last_ticket=("created_at", "max"),
    slow_share=("first_response_minutes", lambda s: (s > 60).mean()),
    mean_satisfaction=("satisfaction", "mean"),
)
segment = pd.cut(customers["tickets"], bins=[0, 2, 5, 1_000], labels=["occasional", "regular", "heavy"])
customers = customers.assign(segment=segment)
```

Result: 276 occasional, 342 regular and 43 heavy customers. `pd.cut` turns a number into ordered intervals; the bins `(0, 2]`, `(2, 5]` and `(5, 1000]` include their right edge. The check `customers["tickets"].sum() == len(tickets)` proves that no ticket was lost or double-counted.

---

## Lesson 1.7

### Exercise 1.7.1: Test the Cleaning Functions

The module [code/exercises/cleaning.py](code/exercises/cleaning.py) contains the pipeline of Lesson 1.7 with `logging` instead of `print`. The tests:

```python
@pytest.mark.parametrize(("text", "expected"), [("€1,234.50", 1234.5), ("31.50 EUR", 31.5), ("", None)])
def test_parse_money(text: str, expected: float | None) -> None:
    value = cleaning.parse_money(pd.Series([text], dtype="string")).iloc[0]
    assert (pd.isna(value) and expected is None) or value == expected


def test_normalize_channel_rejects_unknown_values() -> None:
    with pytest.raises(ValueError, match="sms"):
        cleaning.normalize_channel(pd.Series(["email", "SMS "]))


def test_clean_tickets_on_raw_export() -> None:
    cleaned = cleaning.clean_tickets(pd.read_csv(DATA_DIR / "support_tickets_raw.csv"))
    assert len(cleaned) == 2000 and cleaned["ticket_id"].is_unique
    assert set(cleaned["channel"].cat.categories) == set(cleaning.CHANNELS)
```

`match="sms"` checks that the error message names the offending value: a test of the **quality of the error**, not only its existence.

### Exercise 1.7.2: A New, Messier Export

The pipeline gains two parameters, passed to the steps with `pipe`:

```python
def clean_tickets(raw, channels=CHANNELS, date_formats=None):
    return (
        raw.pipe(clean_column_names)
        .pipe(drop_duplicates)
        .pipe(normalize_labels, channels)
        .pipe(parse_dates, date_formats)
        ...
    )
```

```python
with pytest.raises(ValueError, match="sms"):
    cleaning.clean_tickets(raw)            # safe default: fail on the unknown channel
cleaned = cleaning.clean_tickets(
    raw,
    channels=cleaning.CHANNELS | {"sms"},
    date_formats=["%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M", "%d/%m/%Y %H:%M"],
)
assert (cleaned["channel"] == "sms").sum() == 10
assert (cleaned["created_at"] == pd.Timestamp("2026-02-05 09:00")).sum() == 10
```

**The point of the exercise:** the pipeline did not silently absorb the new data. It failed, a human decided that SMS is a legitimate new channel and that the new dates are day-first, and the decisions are now explicit in the call. With `format="mixed"`, pandas would have had to guess the date order; a wrong guess would have moved 10 tickets three months.

### Exercise 1.7.3: Pandas Checks versus Pydantic Rows

Measured on the cleaned tickets (four checks), on the machine used for this program:

| Rows | Vectorized pandas checks | Conversion to dictionaries | Pydantic, row by row |
|---|---|---|---|
| 2,000 | 1.0 ms | 3.9 ms | 1.2 ms |
| 200,000 | 11.7 ms | 228 ms | 122 ms |

At 2,000 rows, both are instantaneous: Pydantic's validation core is written in Rust and is fast. At 200,000 rows, the vectorized checks are about 10 times faster than Pydantic, and about 30 times faster once the conversion of rows to dictionaries is counted.

**When to use which.** Vectorized checks suit **datasets**: column rules, statistics, uniqueness, relationships between columns, on data at rest. Pydantic suits **records at a boundary**: an API request, a message from a queue, a model's JSON reply, where each record arrives alone and must be rejected or accepted individually with a precise error. Many pipelines use both: Pydantic at ingestion of individual records, pandas checks on the assembled dataset.

---

## Lesson 1.8

### Exercise 1.8.1: Is One Channel Worse?

```python
stats = tickets.groupby("channel")["satisfaction"].agg(["mean", "std", "count"])
stats["ci95"] = 1.96 * stats["std"] / np.sqrt(stats["count"])
stats = stats.sort_values("mean")

fig, ax = plt.subplots(figsize=(7, 3.8))
ax.errorbar(stats["mean"], stats.index, xerr=stats["ci95"], fmt="o", capsize=4)
for channel, row in stats.iterrows():
    ax.annotate(f"n={int(row['count'])}", (row["mean"] + row["ci95"] + 0.02, channel), va="center")
ax.set(xlim=(3.6, 4.5), xlabel="Mean satisfaction (1-5), with 95% confidence interval",
       title="No channel is clearly worse: the intervals overlap")
```

```text
          mean    std  count   ci95
web_form  4.000  0.897    150  0.144
phone     4.058  0.945    156  0.148
email     4.090  0.872    458  0.080
chat      4.107  0.903    326  0.098
```

![Satisfaction by channel](code/exercises/figures/ex_1_8_1_satisfaction_by_channel.png)

Web form has the lowest mean (4.00), but its interval (3.86 to 4.14) overlaps those of all other channels. The honest conclusion is that the data does not show a meaningful difference. A bar chart of means without intervals would have suggested a ranking that the data does not support. (Dots rather than bars are used because the axis does not start at zero, as in Lesson 1.8.)

### Exercise 1.8.2: Fix a Bad Chart

Problems in the original:

1. A **pie chart** for comparing five categories: humans compare angles and areas poorly; bars are read precisely.
2. **Arbitrary saturated colors** with no meaning, some hard to distinguish for color-blind readers.
3. **Exploded slices** add distortion without information.
4. **No values or percentages**: the reader must estimate.
5. **No sorting**: the ranking is not visible.
6. **Vague title** ("Categories") with no finding.
7. Global `plt` calls and no `close`: fragile in a script that creates several charts.

Corrected version:

```python
shares = tickets["category"].value_counts(normalize=True).sort_values()
fig, ax = plt.subplots(figsize=(7, 3.5))
bars = ax.barh(shares.index, shares.values * 100, color="#55A868")
ax.bar_label(bars, fmt="%.0f%%", padding=3)
ax.set(xlim=(0, 40), xlabel="Share of tickets (%)", title="Technical issues are a third of all tickets")
fig.tight_layout()
fig.savefig("categories.png", dpi=110)
plt.close(fig)
```

### Exercise 1.8.3: A Clean EDA Notebook (approach)

A good notebook has: a first cell with `%load_ext autoreload` and `%autoreload 2`; imports of `clean_tickets` from `cleaning.py` (not a copy of the code); a short Markdown cell before each chart stating the question; one sentence after each chart stating the answer; no cell that depends on a cell below it. The checks: `nbstripout --install` has been run in the repository (`git diff` of the notebook after running it shows no outputs), and *Restart* followed by *Run All* finishes without errors.
