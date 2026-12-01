# Week 1 Assessment: Answers and Scoring

Score yourself strictly. For each lost point, write the topic in the *Topics to revise* section of your progress tracker.

## Part A: Concepts (20 points)

| Question | Answer | Explanation | Revise |
|---|---|---|---|
| A1 | **b** | `--locked` fails when the lockfile does not match `pyproject.toml`, instead of updating it | Lesson 1.1, Step 7 |
| A2 | **c** | The package is not importable from the project root, so tests use the installed package | Lesson 1.2; Chapter 2, section 2.4 |
| A3 | **b** | API calls are I/O-bound; asyncio handles many concurrent waits in one thread; a semaphore respects rate limits | Lesson 1.3, Step 6; Chapter 2, section 2.2 |
| A4 | **b** | A generator is exhausted after one full iteration | Lesson 1.3, Step 3 |
| A5 | **c** | Lax mode converts compatible values | Lesson 1.4, Step 1 |
| A6 | **a** | `b[:, None]` has shape `(100, 1)`, broadcast across the 3 columns | Lesson 1.5, Step 5 |
| A7 | **c** | Basic slicing returns a view; fancy and boolean indexing return copies | Lesson 1.5, Step 4 |
| A8 | **b** | Chained assignment never writes back under copy-on-write; `ChainedAssignmentError` warning | Lesson 1.6, Step 9 |
| A9 | **b** | Duplicated keys on the right side multiply matching rows; unmatched rows would not add rows in a left join | Lesson 1.6, Step 6 |
| A10 | **c** | The probability of being missing depends on the missing value itself | Lesson 1.7, Step 7; Chapter 3, section 3.9 |

## Part B: Short Answers (30 points)

Award 6 points per answer: 2 for the core idea, 2 for the reasoning, 2 for the practical consequence. Model answers:

**B1.** `pandas>=3.0` in `pyproject.toml` declares compatibility: any pandas 3 version (and above) is acceptable, which lets the resolver combine packages and lets you upgrade. `pandas==3.1.2` in `uv.lock` (with hashes, along with every transitive dependency) records exactly what is installed, so every machine, CI job and container gets the same environment. Ranges without a lockfile drift over time and can silently change results; a lockfile without ranges makes upgrades and combinations painful. Together they give flexibility in declarations and reproducibility in installations.

**B2.** A schema describes the expected structure but does not guarantee the output: depending on the model and the API mode, output may not respect the schema, may be truncated by a token limit, or may be structurally valid but wrong (an invalid category, a value out of range, a hallucinated identifier). Writing it directly into the database would corrupt data or crash downstream code, and an attacker could even influence the text through prompt injection. Treat model output as untrusted input: parse and validate it with a Pydantic model (`model_validate_json`), handle validation errors (retry with the error message, fall back, or route to a human), log failures, and only then store typed, validated objects.

**B3.** In a Python loop, each step manipulates full Python objects: type checks, method dispatch and the creation of a new object per result, executed by the interpreter. A vectorized NumPy expression makes a single call into compiled native code, which loops over raw numbers stored contiguously in memory, often using CPU instructions that process several numbers at once. The Python overhead is paid once per operation instead of once per element, so the speed-up is typically 10 to more than 100 times, depending on the operation (expressions that create temporary arrays gain less than single fused calls such as `np.dot`).

**B4.** `errors="coerce"` turns every unparseable value into a missing value silently. A new placeholder, a different format (`1.234,50`), a currency symbol or an upstream bug would all become `NaN` without any error, and missing data would appear without anyone noticing. To make it safe, the pipeline should identify the values that were coerced (non-missing input that became missing output), log or count them, assert that they belong to known placeholders, and fail or alert when an unexpected value or an unusual number of failures appears.

**B5.** Not automatically. Values above the IQR bound are statistically unusual, not necessarily wrong; a 300-minute wait is plausible, and those tickets are the most important ones for understanding customer dissatisfaction. Removing them would make the service look better than it is. Remove only impossible values (negative durations, placeholders such as 99999). For plausible extremes: investigate a sample, keep them, add an outlier flag, use robust statistics (median, percentiles), and report results with and without them if they change conclusions.

## Part C: Practical Task (50 points)

### Expected results

After cleaning: 12 unique requests (the duplicate `r-008` removed), 1 unparseable timestamp (`not logged`), 2 missing latencies (`r-004` timed out; `r-005` has an impossible negative value), feedback counts `up: 6`, `down: 3`.

| Model | Requests | Timeouts | p50 latency | p95 latency | Total cost | Tokens | Thumbs-up rate |
|---|---|---|---|---|---|---|---|
| large-model | 5 | 1 | 3180.0 | 3996.5 | 0.0424 | 5,282 | 0.5 |
| small-model | 7 | 0 | 985.0 | 1280.0 | 0.0029 | 4,546 | 0.8 |

How the less obvious numbers arise:

- **large-model p50:** valid latencies are 2600, 2950, 3410 and 4100 (r-004 timed out), so the median is (2950 + 3410) / 2 = 3180.
- **large-model p95:** with linear interpolation (pandas' default), the position is 0.95 x (4 - 1) = 2.85, so 3410 + 0.85 x (4100 - 3410) = 3996.5.
- **small-model thumbs-up rate:** rated requests are r-001 (up), r-005 (up), r-007 (down, after lowercasing), r-008 (up, counted once) and r-010 (up); r-002 is empty and r-012 is `n/a`. So 4 / 5 = 0.8.
- **Timed-out requests still count** in `requests`, cost and tokens: they happened and were billed (here at 0), but they have no latency to report.

### Reference solution

The complete, tested reference is in [code/assessment/llm_logs.py](code/assessment/llm_logs.py) with six tests in [code/assessment/test_llm_logs.py](code/assessment/test_llm_logs.py). The core of `clean`:

```python
def clean(df: pd.DataFrame) -> pd.DataFrame:
    deduplicated = df.drop_duplicates(subset="request_id", keep="first")
    latency_text = deduplicated["latency_ms"].str.strip().str.lower()
    latency = pd.to_numeric(latency_text, errors="coerce")
    feedback = deduplicated["feedback"].str.strip().str.lower()
    return deduplicated.assign(
        model=deduplicated["model"].str.strip().str.lower().astype("category"),
        timestamp=pd.to_datetime(deduplicated["timestamp"], format="mixed", errors="coerce"),
        timed_out=latency_text == "timeout",
        latency_ms=latency.mask(latency < 0),
        cost_usd=pd.to_numeric(deduplicated["cost"].str.replace("$", "", regex=False)),
        feedback=feedback.where(feedback.isin(["up", "down"])),
    ).drop(columns="cost")
```

`load` reads `latency_ms` and `feedback` as text (`dtype={"latency_ms": "string", "feedback": "string"}`), so that `timeout` and empty strings are handled explicitly instead of letting pandas guess a type.

### Justifications expected (3 points)

- **Negative latency:** impossible, so it carries no information about the real duration; it becomes missing (an invalid-value flag would be even better). Keeping it would distort percentiles; setting it to 0 would invent a value.
- **Timeout:** the request did not complete, so it has no latency; reporting it as missing latency **and** counting it in `timeouts` keeps both facts visible. Replacing it with the timeout limit would mix two different things.
- **Thumbs-up rate:** only requests with feedback carry information about satisfaction; counting unrated requests as "not up" would lower the rate artificially. The denominator must be stated (5 rated requests out of 7 for small-model), and with such small numbers the rate is not reliable.

### Scoring notes

- Cleaning (15): 2.5 points for each of the six sub-requirements.
- Summaries (12): 1 point per correct value in the table above, for the 12 most important values (requests, timeouts, p50, p95, cost, thumbs-up for both models).
- Tests (10): 2 points per meaningful test, maximum 10; tests that only check that a function returns "something" earn nothing.
