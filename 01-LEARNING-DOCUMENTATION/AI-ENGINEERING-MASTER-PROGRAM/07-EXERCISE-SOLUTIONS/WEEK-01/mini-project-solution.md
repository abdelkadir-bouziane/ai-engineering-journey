# Week 1 Mini-Project Solution: datakit

> Read this only after building your own version of [the mini-project](../../01-PHASE-1-AI-FOUNDATIONS/WEEK-01-ADVANCED-PYTHON/mini-project.md). Compare designs rather than copying code: there are several good solutions.

The complete reference implementation is in [code/datakit/](code/datakit/README.md). It passes `ruff check`, `ruff format --check`, `mypy --strict` (with pandas-stubs and the Pydantic plugin) and 25 tests with 95% coverage, in about one second.

```bash
cd code/datakit
uv sync
uv run pytest --cov=datakit
```

## 1. Design Decisions

| Decision | Reason | Alternative |
|---|---|---|
| Functions take and return pandas objects, never modify their input | Composable with `pipe`; no hidden side effects; easy to test | Mutating in place is faster for huge data, but makes bugs much harder to find |
| One module per concern, public API re-exported in `__init__.py` | Users import `from datakit import parse_number` without knowing the internal layout; modules can be reorganized later | A single `utils.py` grows into an unmaintainable file |
| Errors raised, never swallowed (collisions, unknown labels) | Silent data loss is the worst failure in data pipelines | Logging warnings only: easy to miss |
| `UnknownLabelError` subclasses `ValueError` and stores `values` | Callers can catch it specifically and show the unexpected values | A plain `ValueError` with only a message is hard to handle programmatically |
| Pydantic models for the profile | Validated, JSON-serializable, documented structure; ready for a future "profile diff" | Plain dictionaries: no validation, no schema |
| Only the CLI touches files and logging | The library stays pure and reusable in notebooks, services and tests | Reading files inside library functions couples them to the file system |

## 2. The Interesting Parts of the Code

### `to_snake_case`: order matters

```python
_NON_WORD = re.compile(r"[^0-9a-zA-Z]+")
_CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def to_snake_case(name: str) -> str:
    name = _CAMEL_BOUNDARY.sub("_", name.strip())
    name = _NON_WORD.sub("_", name).strip("_").lower()
    return re.sub(r"_+", "_", name)
```

The camelCase boundary (`ticketID` -> `ticket_ID`) must be detected **before** lowercasing, otherwise the information is gone. The look-behind and look-ahead (`(?<=...)(?=...)`) insert an underscore without consuming characters. Compiling the patterns once at module level is a small, free optimization.

### `parse_number`: conventions first, then strip

```python
def parse_number(series: pd.Series, decimal: Literal[".", ","] = ".") -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return series.astype("float64")
    text = series.astype("string").str.strip()
    if decimal == ",":
        text = text.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    else:
        text = text.str.replace(",", "", regex=False)
    cleaned = text.str.replace(r"[^0-9.\-]", "", regex=True)
    cleaned = cleaned.mask(cleaned == "")  # empty strings become missing
    return pd.Series(pd.to_numeric(cleaned, errors="coerce"), index=series.index, dtype="float64")
```

- The decimal convention is handled **before** removing symbols; otherwise `1.234,50` cannot be interpreted.
- `regex=False` for literal replacements: `.` is a special character in regular expressions.
- The two last lines were rewritten to satisfy `mypy --strict` with pandas-stubs: `replace("", pd.NA)` matches no typed overload, and `pd.to_numeric` returns an untyped value. Wrapping the result in `pd.Series(..., dtype="float64")` makes the type explicit and guarantees a float column even when every value is missing.
- Limitation, stated honestly: a value like `"1,5"` with the default dot convention becomes `15.0`. A library cannot guess conventions; the caller must declare them.

### `parse_datetime`: first matching format wins

```python
result = pd.Series(pd.NaT, index=series.index, dtype="datetime64[us]")
for fmt in formats:
    missing = result.isna()
    if not missing.any():
        break
    parsed = pd.to_datetime(series[missing], format=fmt, errors="coerce")
    result[missing] = parsed.astype("datetime64[us]")
```

Each format is applied only to values that no previous format could parse. The declared order is the priority order, which removes ambiguity: if you list a day-first format before a month-first one, `05/01/2026` is 5 January.

### `standardize_missing`: compare normalized text, replace original values

```python
is_placeholder = series.astype("string").str.strip().str.lower().isin(normalized)
result[column] = series.mask(is_placeholder.fillna(False).astype(bool), np.nan)
```

The comparison uses a normalized copy, but the replacement is applied to the **original** column, so values that are not placeholders keep their exact original form. `fillna(False)` handles values that were already missing, because `isin` on a missing value returns missing in the nullable string type.

## 3. Results on the Week 1 Data

```bash
uv run datakit clean ".../WEEK-01-ADVANCED-PYTHON/code/data/support_tickets_raw.csv" --out output/clean.parquet
```

```text
INFO rows_in                  2025
INFO placeholders_to_missing  98
INFO duplicates_removed       25
INFO rows_out                 2000
```

The 98 placeholders are the 75 `not rated` satisfaction values and the 23 `not available` dates (counted before duplicates are removed, which is why Lesson 1.7 reports 22 unparseable dates after deduplication). Generic cleaning stops here on purpose: label synonyms, value ranges and business rules (such as "resolution time only for resolved tickets") are dataset-specific and belong in a project-specific pipeline that **uses** datakit, like the one you build in the assignment.

The same command profiles the 12,063 Bordeaux listings of Inside Airbnb (90 columns) in about half a second, which is a good sign that the functions are vectorized.

## 4. Common Mistakes Seen in This Mini-Project

| Mistake | Why it is a problem |
|---|---|
| `df.columns = ...` on the input DataFrame | Modifies the caller's data: a hidden side effect |
| `apply(lambda x: ...)` in `parse_number` | Hundreds of times slower on large columns than `.str` methods |
| Catching every exception in the CLI and printing "error" | Hides bugs; catch the expected `OSError` and `ValueError` only |
| Tests that use the real data files | Slow and brittle; build small DataFrames in the tests and use `tmp_path` |
| Statistics on boolean columns | `True`/`False` are numeric for pandas; exclude them explicitly from numeric statistics |
| No test that inputs are unchanged | The immutability requirement is then just a hope |

## 5. Going Further

- The stretch goal **profile diff** is the core of data-drift monitoring (Week 20): store the profile of each week's data, and alert when the missing share or the distribution of a column changes.
- The same package structure (pure modules, a thin CLI, Pydantic models for outputs) is the structure of the evaluation harness you will build in Week 13.
