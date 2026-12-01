# Mini-Project: datakit, a Typed Data-Cleaning Toolkit

| | |
|---|---|
| **Week** | 1 - Advanced Python for AI |
| **Time** | 2 hours (core), plus 1-2 hours of stretch goals |
| **Skills** | Project structure, type hints, pandas, Pydantic, pytest, CLI design |
| **Reference solution** | [07-EXERCISE-SOLUTIONS/WEEK-01/mini-project-solution.md](../../07-EXERCISE-SOLUTIONS/WEEK-01/mini-project-solution.md) (open it only after building your own version) |

## 1. Overview

In Lesson 1.7, you wrote cleaning functions specific to one dataset. Most of that work is generic: every dataset needs column names in snake_case, placeholder values converted to missing values, numbers parsed from text, dates parsed from several formats, outliers flagged and a quality profile. In this mini-project, you build **datakit**: a small, reusable, fully typed and tested Python package with a command-line interface, that you will use in the Week 1 assignment and again in later weeks.

## 2. Business Problem

A data team receives CSV exports from many systems (support, billing, product). Each analyst rewrites the same cleaning code in notebooks, with small differences and bugs. Results differ between analysts, and nobody can say exactly what was done to the data. The team wants one shared, tested library and a CLI that anyone can run on a new file to get a quality profile and a first generic cleaning.

## 3. Objectives

1. Practice the project structure of Lesson 1.2 on a real library.
2. Turn the one-off cleaning code of Lesson 1.7 into general, reusable functions.
3. Design small, pure, well-typed function interfaces.
4. Use Pydantic for a structured output (the profile) that can be exported as JSON.
5. Reach high test coverage with fast, deterministic tests.

## 4. Functional Requirements

| ID | Function | Requirement |
|---|---|---|
| F1 | `to_snake_case(name)` | `"First Response (min)"` -> `first_response_min`; `"ticketID"` -> `ticket_id`; spaces, punctuation and repeated underscores handled |
| F2 | `clean_column_names(df, rename=None)` | Applies F1 to all columns, then optional explicit renames; **raises** if two columns end up with the same name |
| F3 | `standardize_missing(df, placeholders=..., columns=None)` | Replaces placeholder strings (`"N/A"`, `"not rated"`, `"-"`, ...) by missing values, ignoring case and surrounding spaces; only text columns are changed |
| F4 | `missing_report(df)` | DataFrame with the count and share of missing values per column, worst first |
| F5 | `parse_number(series, decimal=".")` | `"€1,234.50"`, `"31.50 EUR"`, `"$75.81"`, `"-12"` -> floats; with `decimal=","`, `"1.234,50 €"` -> 1234.5; unparseable -> missing |
| F6 | `parse_bool(series)` | `t/f`, `true/false`, `yes/no`, `1/0` (any case) -> nullable boolean; anything else -> missing |
| F7 | `parse_datetime(series, formats=None)` | Tries explicit formats **in order**; without formats, uses pandas' mixed inference; unparseable -> `NaT` |
| F8 | `normalize_labels(series, synonyms=None, allowed=None)` | Strip, lowercase, collapse spaces, map synonyms, return a category; raises a custom `UnknownLabelError` listing unexpected values when `allowed` is given |
| F9 | `iqr_bounds(series, k=1.5)` and `flag_outliers(series, method="iqr" \| "zscore", threshold=None)` | Boolean flags; missing values never flagged; constant series never flagged |
| F10 | `profile_dataframe(df)` | Returns a Pydantic `DatasetProfile` (rows, duplicate rows, one `ColumnProfile` per column: dtype, missing count and share, distinct count, examples, min/median/max for numeric columns), with a `to_markdown()` method |
| F11 | CLI `datakit profile FILE [--json]` | Prints the profile as Markdown or JSON; accepts `.csv`, `.csv.gz`, `.parquet` |
| F12 | CLI `datakit clean FILE --out OUT` | Applies F2, F3 and exact-duplicate removal; writes CSV or Parquet; logs a short report (rows in, placeholders converted, duplicates removed, rows out) |

## 5. Non-Functional Requirements

- **Pure functions:** no function modifies its input DataFrame or Series (test it).
- **Typed:** `mypy --strict` passes, with `pandas-stubs` installed.
- **Clean:** `ruff check` and `ruff format --check` pass.
- **Tested:** at least 90% line coverage; each function has tests for normal input, edge cases (empty, missing values) and invalid input.
- **Fast feedback:** the whole test suite runs in under 5 seconds.
- **Clear errors:** invalid inputs raise exceptions with messages that name the problem; the CLI returns a non-zero exit code and prints the message on standard error.

## 6. Technology Stack

Python 3.13, uv, pandas 3, pyarrow (Parquet), Pydantic 2, pytest and pytest-cov, Ruff, mypy with pandas-stubs and the Pydantic mypy plugin.

## 7. Design

```mermaid
flowchart LR
    CLI[cli.py<br/>argparse, I/O, exit codes] --> COL[columns.py]
    CLI --> MIS[missing.py]
    CLI --> PRO[profile.py<br/>Pydantic models]
    PAR[parsing.py] --> PD[(pandas)]
    OUT[outliers.py] --> PD
    COL --> PD
    MIS --> PD
    PRO --> PD
```

Each module is a group of pure functions around one concern. Only `cli.py` reads and writes files, configures logging and talks to the user. The public API is re-exported from `datakit/__init__.py`, so users write `from datakit import parse_number`.

## 8. Folder Structure

```text
03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/datakit/
├── pyproject.toml
├── uv.lock
├── README.md
├── src/datakit/
│   ├── __init__.py        ← re-exports the public API
│   ├── columns.py         ← F1, F2
│   ├── missing.py         ← F3, F4
│   ├── parsing.py         ← F5, F6, F7, F8
│   ├── outliers.py        ← F9
│   ├── profile.py         ← F10
│   └── cli.py             ← F11, F12
└── tests/
    ├── test_columns_missing.py
    ├── test_parsing_outliers.py
    └── test_profile_cli.py
```

## 9. Setup

```bash
cd "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01"
uv init --lib --python 3.13 datakit
cd datakit
uv add pandas pyarrow pydantic
uv add --dev pytest pytest-cov ruff mypy pandas-stubs
```

Add to `pyproject.toml` (adapt from Lesson 1.2):

```toml
[project.scripts]
datakit = "datakit.cli:main"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "SIM", "RUF"]

[tool.mypy]
strict = true
plugins = ["pydantic.mypy"]
```

## 10. Step-by-Step Implementation

Work test-first where you can: write two or three tests for a function, then implement it.

### Task 1: Column names (F1, F2) · 20 min

Write `to_snake_case` with two regular expressions: one that inserts an underscore at camelCase boundaries (a lowercase letter or digit followed by an uppercase letter), and one that replaces every run of non-alphanumeric characters by an underscore. Then `clean_column_names`.

**Acceptance:** the six examples below pass as one parametrized test.

```python
("First Response (min)", "first_response_min"),
("Channel ", "channel"),
("ticketID", "ticket_id"),
("Satisfaction (1-5)", "satisfaction_1_5"),
("already_snake", "already_snake"),
("  weird--name!! ", "weird_name"),
```

<details>
<summary>Hint</summary>

Apply the camelCase rule *before* lowercasing. To assign new names without modifying the input, copy the DataFrame and set `result.columns = pd.Index(new_names)`.

</details>

### Task 2: Missing values (F3, F4) · 20 min

**Acceptance:** for `["4", " N/A ", "not rated", "5"]`, the result has missing values exactly at positions 1 and 2; numeric columns are untouched; the input DataFrame still has no missing values after the call.

<details>
<summary>Hint</summary>

Compare `series.astype("string").str.strip().str.lower()` with a set of placeholders using `.isin(...)`, then use `series.mask(condition, np.nan)`. Skip columns whose dtype is not text (`pd.api.types.is_string_dtype`).

</details>

### Task 3: Parsers (F5 to F8) · 35 min

Implement the four parsers and the `UnknownLabelError` exception (a subclass of `ValueError` that stores the column name and the list of unexpected values).

**Acceptance:**

- `parse_number(["€1,234.50", "31.50 EUR", "$75.81", "-12", "", None, "abc"])` gives `[1234.5, 31.5, 75.81, -12.0, NaN, NaN, NaN]`.
- `parse_number(["1.234,50 €", "12,5"], decimal=",")` gives `[1234.5, 12.5]`.
- `parse_bool(["t", "F", " yes ", "0", "maybe", None])` gives `[True, False, True, False, <NA>, <NA>]` with dtype `boolean`.
- `parse_datetime(["2026-01-05 10:00:00", "05/01/2026 09:00", "not available"], formats=["%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M"])` parses the second value as **5 January**.
- `normalize_labels(["email", "sms"], allowed={"email"})` raises `UnknownLabelError` whose `values` attribute is `["sms"]`.

<details>
<summary>Hint 1: parse_number</summary>

For the dot convention, remove commas (thousands separators); for the comma convention, remove dots then replace the comma by a dot. Then remove every character that is not a digit, a dot or a minus sign, turn empty strings into missing values, and call `pd.to_numeric(..., errors="coerce")`.

</details>

<details>
<summary>Hint 2: parse_datetime with several formats</summary>

Start with a Series full of `NaT`. For each format, parse only the values that are still missing, and fill them in. This way the first matching format wins, in the order you declared.

</details>

### Task 4: Outliers (F9) · 15 min

**Acceptance:** in `[10, 11, 12, 13, 14, 100, NaN]`, only 100 is flagged; a constant series has no z-score outliers (no division by zero); `iqr_bounds` of an all-missing series raises `ValueError`.

### Task 5: Profile (F10) · 25 min

Define two Pydantic models, `ColumnProfile` and `DatasetProfile`, with constraints (`missing >= 0`, `0 <= missing_share <= 1`). Then `profile_dataframe` and `to_markdown`.

**Acceptance:** the profile of the raw support tickets reports 2,025 rows and 25 exact duplicate rows; `model_dump_json()` works.

<details>
<summary>Hint</summary>

Compute numeric statistics only when `pd.api.types.is_numeric_dtype(series)` is true and the column is not boolean; otherwise leave them as `None`. Convert NumPy numbers to Python `int` and `float` before passing them to Pydantic.

</details>

### Task 6: CLI (F11, F12) · 25 min

Use `argparse` with two subcommands, as in Lesson 1.2. `main(argv)` returns an exit code. Reading and writing files happens only here.

**Acceptance:**

```bash
uv run datakit profile ../lesson-code/data/support_tickets_raw.csv
uv run datakit clean ../lesson-code/data/support_tickets_raw.csv --out output/tickets.parquet
```

The `clean` command logs:

```text
INFO rows_in                  2025
INFO placeholders_to_missing  98
INFO duplicates_removed       25
INFO rows_out                 2000
```

### Task 7: Quality gates · 10 min

```bash
uv run ruff format . && uv run ruff check .
uv run mypy src tests
uv run pytest --cov=datakit --cov-report=term-missing
```

All three must pass, with coverage of at least 90%.

> **Note:** with `pandas-stubs`, mypy checks pandas calls precisely. You may hit errors such as "No overload variant of replace matches", because the stubs describe exactly which argument types each method accepts. Read the error, then either choose a method whose signature fits (for example `mask` instead of `replace` with `pd.NA`), or construct the result explicitly (`pd.Series(..., dtype="float64")`). Avoid `# type: ignore` unless you can explain why it is safe.

## 11. Testing Strategy

| Level | What | How |
|---|---|---|
| Unit | Every function in `columns`, `missing`, `parsing`, `outliers`, `profile` | Small hand-made Series and DataFrames; parametrized cases |
| Immutability | Inputs are not modified | Assert on the input after the call |
| Error paths | Collisions, unknown labels, empty series, unsupported files | `pytest.raises(..., match=...)`, CLI exit codes |
| CLI | Both subcommands end to end | `tmp_path` CSV fixture; `capsys` for output; read the written Parquet back |

## 12. Common Problems

| Problem | Cause | Fix |
|---|---|---|
| `ValueError: assignment destination is read-only` | Modifying an array returned by `to_numpy()` (pandas 3) | `to_numpy(copy=True)`, or work with pandas methods |
| Placeholders not replaced in a column | The column is numeric because pandas already read `"N/A"` as missing | Expected: pandas recognizes common placeholders itself; datakit handles the others |
| `parse_datetime` swaps day and month | Mixed inference on ambiguous dates | Pass explicit formats, day-first ones included |
| mypy complains about `Series` methods | pandas-stubs is strict | See the note in Task 7 |
| `datakit` command not found | The project was created without a build system or the script entry is missing | `uv init --lib` (or `--package`) and `[project.scripts]` |

## 13. Expected Final Result

- A package installable with `uv sync`, with a `datakit` command.
- At least 20 tests, passing in about a second, with 90% or more coverage.
- `ruff` and `mypy --strict` clean.
- A Markdown profile of the raw support tickets that shows the problems you found by hand in Lesson 1.7: 16 distinct channel spellings, 25 duplicates, text-typed dates and scores.

## 14. Stretch Goals

1. **`datakit validate FILE --schema schema.json`:** validate each row against a JSON schema exported from a Pydantic model, and report error counts by field (Lesson 1.4, Step 8).
2. **Profile diff:** `datakit diff old.json new.json` compares two saved profiles and reports columns whose missing share or distinct count changed by more than a threshold, the seed of a data-drift check (Week 20).
3. **Plugin synonyms:** load label synonyms from a YAML or TOML file so that analysts can extend them without code changes.
4. **Publish locally:** build a wheel with `uv build` and install it in another project with `uv add ../datakit/dist/datakit-0.1.0-py3-none-any.whl`.
