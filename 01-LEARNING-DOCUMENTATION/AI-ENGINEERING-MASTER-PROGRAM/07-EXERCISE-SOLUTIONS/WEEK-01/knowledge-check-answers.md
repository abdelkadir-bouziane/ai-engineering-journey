# Week 1 Knowledge Check Answers

Answer each question from memory first, out loud or in writing, then compare. If your answer misses the key idea, re-read the lesson section before moving on.

---

## Lesson 1.1: Environments and Dependencies

**KC 1.1.1** The range in `pyproject.toml` (`pandas>=3.0`) declares what the project is **compatible** with. The version in `uv.lock` (`pandas==3.1.2`, with hashes) records what is **actually installed**, for every package in the tree, including transitive dependencies. You need both: ranges let the resolver combine packages and upgrade deliberately; the lockfile makes installations identical everywhere until you choose to upgrade.

**KC 1.1.2** It means `uv.lock` no longer matches `pyproject.toml`: someone changed the dependencies without updating and committing the lockfile. Fix it locally with `uv lock` (or `uv sync`), review the change, and commit the new `uv.lock`. The failure is the intended protection: CI must not silently test a different set of versions than the one committed.

**KC 1.1.3** `uv run` finds the project environment itself (`.venv` next to `pyproject.toml`), makes sure it is in sync with the lockfile, and runs the command with that environment's interpreter and executables. Activation only changes your shell's `PATH`; `uv run` does the equivalent for one command, so the result does not depend on which shell or environment happens to be active.

**KC 1.1.4** `uv pip install` installs a package into the environment without recording it in `pyproject.toml` or `uv.lock`. `uv sync` makes the environment match the lockfile exactly, so it removes packages that are not in it. To keep a package, add it with `uv add`.

**KC 1.1.5** For a folder of scripts or notebooks that will never be imported as a package or installed (for example the lesson code of a week, or a one-off analysis). `--no-package` creates no build system, so the project itself is not installed into the environment, and you run files directly.

## Lesson 1.2: Project Structure and Tooling

**KC 1.2.1** Because the decision belongs to the caller. Skipping silently hides data loss; raising on the first bad row makes one typo in a 100,000-row export stop everything. Returning the errors with line numbers lets the caller log them, count them, stop above a threshold, or write them to a quarantine file, and makes the behavior testable.

**KC 1.2.2** Logging configuration is global to the process. A library that calls `basicConfig` imposes its format and level on every application that imports it, can create duplicate handlers, and makes the application's own configuration ineffective. Libraries create named loggers (`logging.getLogger(__name__)`) and let the application decide where and how records are written.

**KC 1.2.3** With the package under `src/`, the project root is not on the import path, so tests cannot accidentally import local files instead of the installed package. Tests therefore exercise the package exactly as users will, which catches packaging mistakes such as a missing module or an import that only works from the project folder.

**KC 1.2.4** Taking `argv` lets tests call `main(["report", path])` directly, in-process, without spawning a subprocess, which is fast and lets them capture output with `capsys`. Returning an integer exit code (instead of calling `sys.exit` deep inside) keeps the function testable and lets the `__main__` block pass the code to the operating system, where scripts and CI pipelines read it.

**KC 1.2.5** Response times are skewed: a few extremely slow tickets pull the mean far above a typical value, while the median is robust to them. The median also corresponds to an intuitive statement ("half of the tickets got an answer within X minutes"), which is easier to communicate and to set targets on. (Both should be complemented by high percentiles such as p90 to describe the tail.)

## Lesson 1.3: Advanced Python Features

**KC 1.3.1** `LLMClient` is a `Protocol`, which uses **structural typing**: any object with a compatible `complete` method satisfies it, without inheritance. This makes it easy to swap implementations: a fake client in tests, a rule-based baseline, or different providers, without changing the code that uses the client.

**KC 1.3.2** Nothing: the second loop produces no values. A generator can only be iterated once; after the first loop, it is exhausted. To iterate again, create a new pipeline (call the functions again), or store the results in a list if they fit in memory.

**KC 1.3.3** When an API fails because it is overloaded, many clients fail at the same moment. Without randomness, they all retry after exactly the same delay and overload the API again together ("thundering herd"). Jitter spreads retries over time.

**KC 1.3.4** The semaphore allows two calls at a time. Five calls therefore run in three waves: two, two, then one. Each wave takes about 0.2 seconds, so the total is about 3 x 0.2 = 0.6 seconds.

**KC 1.3.5** `time.sleep` blocks the whole thread, and the event loop runs in that thread. While it sleeps, no other coroutine can make progress, so concurrency disappears: a program that should take one second takes the sum of all sleeps. Use `await asyncio.sleep(...)`, async libraries for I/O, or `asyncio.to_thread` for unavoidable blocking calls.

## Lesson 1.4: Pydantic

**KC 1.4.1** A `mode="before"` field validator receives the **raw input** for one field before type validation; use it to normalize representations (strip, lowercase, map `" E-mail "` to `"email"`). A `mode="after"` model validator receives the **validated model** and can check rules that involve several fields; use it for business rules such as "resolved tickets need a resolution time" or "refunds above 500 need approval".

**KC 1.4.2** A schema constrains the structure but does not guarantee correctness or even compliance in every case: not every model or API mode enforces the schema strictly, outputs can be truncated (for example by a token limit), and values can be valid in type but wrong in meaning. Validation catches structural failures reliably and returns precise errors that you can log, count or send back to the model in a retry. Model output is external, untrusted input.

**KC 1.4.3** Strict mode inside your own system, where a string instead of a number signals a bug that should be visible. Lax mode at external boundaries where values legitimately arrive as text: CSV files, HTML forms, query parameters, environment variables.

**KC 1.4.4** `SecretStr` protects against **accidental exposure**: the value is masked in `print`, `repr`, logs and tracebacks. It does not protect the secret from code that calls `get_secret_value()`, from a memory dump, or from a `.env` file committed to Git. It reduces one common leak path; secret management still needs `.gitignore`, restricted access and rotation.

**KC 1.4.5** The model reads the JSON Schema, including descriptions, to understand what each field means and how to fill it. A field called `needs_human` without a description is ambiguous; with "True if an agent must review before replying", the model has an instruction. Descriptions are part of the prompt.

## Lesson 1.5: NumPy

**KC 1.5.1** `a.sum(axis=0)` has shape `(10,)` (the 64 rows disappear), `a.sum(axis=1)` has shape `(64,)` (the 10 columns disappear), and `a.sum(axis=0, keepdims=True)` has shape `(1, 10)`.

**KC 1.5.2** `a[2:5]` (basic slicing) is a view. `a.reshape(-1)` is a view when the memory layout allows it, which is the case for a normal contiguous array. `a[[2, 3, 4]]` (fancy indexing) and `a[a > 0]` (boolean mask) return copies.

**KC 1.5.3** `(32, 768) @ (768, 10)` gives `(32, 10)`: the inner dimensions match and disappear. `(32, 768) @ (10, 768)` raises an error, because the inner dimensions (768 and 10) do not match; you would need to transpose the second matrix: `(32, 768) @ (768, 10)`.

**KC 1.5.4** Cosine similarity is the dot product divided by the product of the two vectors' lengths. After normalization, every vector has length 1, so the denominator is 1 and the cosine similarity equals the dot product. That is why normalizing once lets a single matrix multiplication compute all similarities.

**KC 1.5.5** Broadcasting aligns shapes from the right: `(500,)` is treated as `(1, 500)`, and combined with `(500, 1)`, both are stretched to `(500, 500)`. You get 250,000 differences instead of 500, without any error. Prevent it by making shapes explicit (`b.ravel()` or `b[:, 0]` to get `(500,)`) and asserting the expected output shape.

## Lesson 1.6: Pandas

**KC 1.6.1** The column contains missing values, represented by `NaN`, which is a floating-point value, so pandas stores the whole column as `float64`. Use the nullable integer dtype `Int64` (capital I), which stores integers and missing values (`<NA>`) without converting to float.

**KC 1.6.2** It checks that the join keys are unique in the right table (each left row matches at most one right row). It prevents the silent **row multiplication** that happens when the lookup table has duplicated keys, which inflates counts, sums and averages computed after the join.

**KC 1.6.3** Wide format has one row per entity and one column per variable or period (for example one column per priority); long (tidy) format has one row per observation, with a column naming the variable. Wide is better for reading and reports; long is better for analysis, grouping and plotting libraries, which expect each variable in its own column.

**KC 1.6.4** Nothing changes in `df`: the first indexing creates a temporary object, the assignment modifies only that temporary, and pandas 3 emits a `ChainedAssignmentError` warning. Write a single assignment: `df.loc[df["price"] < 0, "price"] = 0`.

**KC 1.6.5** Parquet stores the data types (categories, datetimes, nullable integers survive a round trip, while CSV turns them back into text), it is compressed and much smaller, it is much faster to read and write, and it lets you read only the columns you need.

## Lesson 1.7: Data Cleaning

**KC 1.7.1** An unmapped value means the data changed (a new spelling, a new channel, an upstream bug). Keeping it silently would create a new category in every analysis, or hide the problem until much later. Raising forces a human decision, and the error message names the unexpected values so that the decision is quick.

**KC 1.7.2** Because the extreme values are plausible and important: a ticket that waited 300 minutes for a response really happened, and it is exactly the kind of ticket that causes unhappy customers. Removing outliers would make the service look better than it is. Only **impossible** values (negative durations, placeholders) were removed; outliers were flagged so that analyses can include or exclude them deliberately.

**KC 1.7.3** Customers who are unhappy answer the satisfaction survey less often (the data is missing not at random). The rated tickets over-represent happy customers, so their average is higher than the average of all customers. No imputation from the observed scores can correct this, because the missing scores are systematically different.

**KC 1.7.4** Ambiguous dates such as `03/04/2026` can mean March 4th (month first, common in the United States) or April 3rd (day first, common in Europe). Mixed inference may choose an interpretation per value, so some dates can be silently wrong by months. Parse known formats explicitly with `format=` (and `dayfirst=` when relevant).

**KC 1.7.5** Imputed values are invented: a report built on them describes partly fictional data, and nobody can tell which values were real. Missing values should stay visible in reporting data. Imputation is a modeling choice, made later inside the model pipeline, fitted on training data only to avoid data leakage.

## Lesson 1.8: Visualization and Notebooks

**KC 1.8.1** Box plots side by side (or violin plots, or histograms per channel). Response times are skewed, so a bar chart of means hides the shape of each distribution, the spread and the tail, and the mean itself is pulled by extreme values. Box plots show median, quartiles and spread at once.

**KC 1.8.2** A bar encodes a value by its **length** from the baseline; if the axis starts above zero, lengths are no longer proportional to values and small differences look huge. A line encodes values by **position** and shows change; starting the axis elsewhere can be legitimate to make small variations visible, as long as the axis is labeled and the title does not exaggerate.

**KC 1.8.3** Spearman measures whether two variables move together in **rank order** (monotonic relationship), from -1 to 1. Pearson measures a **linear** relationship and is sensitive to extreme values. Here, satisfaction is an ordinal score with five values and response time is heavily skewed, so a rank-based measure is more appropriate.

**KC 1.8.4** The result depended on **hidden state**: a variable defined by a cell that was deleted, edited after running, or executed in a different order. The visible notebook does not reproduce the result. Find the failing cell, fix the order or the missing definition, and re-run until *Restart and Run All* succeeds.

**KC 1.8.5** Outputs make diffs unreadable and repositories large (images are stored as text inside the JSON), and they can contain data, personal information or secrets that would then be committed and pushed. Commit the code and the narrative; regenerate outputs by running the notebook.
