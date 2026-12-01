# Week 1 Interview Questions

Practice these **out loud**, in two minutes or less each, before opening the model answer. Interviewers for AI engineering roles ask Python and data questions to check that you can write production-quality code around models, not only call them. Labels: *Fundamental* (any AI engineering interview), *Intermediate* (most mid-level interviews), *Advanced* (senior or specialized interviews).

---

### 1. Why is Python the main language of AI if it is slow? · Fundamental

<details>
<summary>Model answer</summary>

Python is used as a glue language: the expensive computation runs in optimized native code (C, C++, CUDA, Rust) inside libraries such as NumPy, PyTorch and tokenizers, and Python only orchestrates it. As long as you hand large chunks of work to these libraries (vectorization, batching), the interpreter's overhead is negligible. Python wins on ecosystem, readability and the fact that research and providers publish Python first. Where Python's speed does matter, in tight loops or high-throughput serving, teams use vectorized code, native extensions, or services written in faster languages.

**What the interviewer is looking for:** the glue-language idea, vectorization, and an awareness of when Python overhead actually matters.

</details>

### 2. Explain the GIL and its impact on an LLM application backend · Intermediate

<details>
<summary>Model answer</summary>

CPython's global interpreter lock lets only one thread execute Python bytecode at a time. CPU-bound pure-Python code does not speed up with threads; you use processes or native libraries that release the GIL. An LLM backend, however, is I/O-bound: most of the time is spent waiting for the model provider, the database or the vector store. Waiting releases the GIL, and with asyncio a single thread can keep hundreds of requests in flight. So the right design is async I/O (FastAPI, async SDK clients, httpx) with a concurrency limit for rate limits, and never blocking calls inside coroutines. Python 3.13 added an experimental free-threaded build and 3.14 supports it officially, but it is not the default and not all libraries support it yet.

**Looking for:** I/O-bound versus CPU-bound, asyncio, the danger of blocking calls, rate-limit awareness.

</details>

### 3. How do you make a Python AI project reproducible? · Fundamental

<details>
<summary>Model answer</summary>

At several levels. Environment: one virtual environment per project, dependency ranges in `pyproject.toml`, a committed lockfile (`uv.lock`) with exact versions and hashes, a pinned Python version, and CI installing with `uv sync --locked`; then a container image for the runtime. Code: configuration outside the code, versioned with the code. Data: versioned or at least identified datasets, and raw data never modified in place. Randomness: fixed seeds recorded with the results. For hosted LLMs, full reproducibility is impossible, so you also record the model version, the prompt version and the parameters of each run.

**Looking for:** lockfiles, not just `requirements.txt`; awareness that data, seeds and model versions matter too.

</details>

### 4. How would you structure the code of an AI service so that it is testable? · Intermediate

<details>
<summary>Model answer</summary>

Separate concerns: domain types; I/O boundaries (API handlers, file and database access, model clients); pure functions for logic (prompt construction, parsing, transformations, business rules); configuration from the environment; and a thin entry point that wires them together. External services, especially LLM clients, are accessed through interfaces such as Python protocols, so tests can inject fakes and never call a paid, non-deterministic API. Pure functions get fast unit tests; the boundaries get integration tests; model quality is measured separately with evaluation datasets. A src layout, Ruff, mypy and pytest in CI keep it that way.

**Looking for:** dependency injection or protocols for model clients, pure functions, the distinction between tests and evaluation.

</details>

### 5. What is Pydantic used for in LLM applications? · Fundamental

<details>
<summary>Model answer</summary>

Validation at every boundary. API requests and responses (FastAPI is built on it); configuration and secrets (pydantic-settings, `SecretStr`); and especially model outputs. You define the expected output as a Pydantic model, export its JSON Schema to the provider's structured-output or tool-calling feature, then validate the model's reply with `model_validate_json`. If validation fails, you get precise errors that can be logged or sent back to the model in a retry. Tool arguments chosen by an agent are validated the same way before any action runs.

**Looking for:** the schema-in, validation-out loop, and the principle that model output is untrusted input.

</details>

### 6. What is broadcasting, and what bug can it cause? · Intermediate

<details>
<summary>Model answer</summary>

Broadcasting lets NumPy (and PyTorch) combine arrays of different shapes by aligning shapes from the right and stretching axes of size 1, without copying data. It makes operations such as standardizing all columns (`(X - mean) / std`) one line. The classic bug: combining a vector of shape `(n,)` with a column of shape `(n, 1)` produces an `(n, n)` matrix instead of n values, silently. The result can look plausible (a mean of a wrong matrix) or exhaust memory with large n. The defense is explicit shapes, `keepdims=True` where useful, and shape assertions at function boundaries.

**Looking for:** the right-alignment rule and the `(n,)` versus `(n, 1)` trap.

</details>

### 7. You join two tables and the row count goes up. What happened, and how do you prevent it? · Fundamental

<details>
<summary>Model answer</summary>

The join key is not unique on at least one side, so each matching row is paired with every duplicate: a many-to-many or one-to-many join where a one-to-one or many-to-one was expected. Totals and averages computed afterwards are wrong. Prevention: check key uniqueness before joining, use pandas' `validate="many_to_one"` (or the equivalent constraint in SQL), and compare row counts before and after every important join. Also check key types: an integer key on one side and a string on the other matches nothing.

**Looking for:** duplicate keys, the `validate` argument or equivalent checks, row-count discipline.

</details>

### 8. How do you handle missing values? · Intermediate

<details>
<summary>Model answer</summary>

First, understand why they are missing. Structural missingness (no resolution time for an open ticket) is correct and must not be filled. Values missing completely at random can sometimes be dropped. Values missing at random or not at random need care: if unhappy customers skip a survey, the observed average is biased and no imputation fixes it. For categorical data, an explicit "unknown" category is often best. For modeling, imputation (median, most frequent value, or a model) is part of the model pipeline, fitted on training data only to avoid leakage, often with an indicator column for missingness. For reporting, missing values stay missing and the denominators are stated.

**Looking for:** the reason for missingness first, the MCAR/MAR/MNAR distinction, and leakage awareness.

</details>

### 9. When should you use a notebook, and when not? · Fundamental

<details>
<summary>Model answer</summary>

Notebooks are excellent for exploration, prototyping prompts, visual analysis and communicating results. They are bad for anything that must be reused, tested or deployed: they keep hidden state, can be executed out of order, diff poorly in Git and often contain secrets or data in their outputs. In practice, logic lives in tested modules that notebooks import (with autoreload), notebooks are re-run from a clean kernel before results are trusted, and outputs are stripped before commit.

**Looking for:** hidden state, "promote to modules", reproducibility habits.

</details>

### 10. Describe how you would clean a messy dataset that will be used every month · Advanced

<details>
<summary>Model answer</summary>

I start by profiling: types, missing values, distinct values, duplicates, ranges. Each problem becomes an explicit decision: normalize column names, map known label variants and fail on unknown ones, parse dates with explicit formats, parse numbers with declared conventions, turn placeholders into missing values, remove impossible values, flag rather than delete outliers, and keep structural missingness. I implement each decision as a small pure function, chain them into a pipeline, and validate the result with explicit checks (uniqueness, ranges, relationships between columns). The pipeline produces a cleaning report with counts, raises on unexpected data rather than guessing, writes to a new file (Parquet), and is covered by tests including a deliberately messier export. Every month, the same command runs; when it fails, a human makes a new explicit decision.

**Looking for:** profiling first, explicit and documented decisions, fail-fast on the unexpected, validation, tests and automation instead of a one-off notebook.

</details>
