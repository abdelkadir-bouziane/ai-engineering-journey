# Lesson 1.7: Data Cleaning and Preprocessing

| | |
|---|---|
| **Week** | 1 - Advanced Python for AI |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Lesson 1.6 |
| **Theory** | Ebook Chapter 3, section 3.9 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch03-numerical-computing-and-data-manipulation.md#39-data-quality-and-preprocessing)) |
| **Code** | [`../code/lesson_07_cleaning.py`](../code/lesson_07_cleaning.py) · data: `code/data/support_tickets_raw.csv` |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Profile a messy dataset and list its quality problems by dimension.
2. Normalize column names, categorical labels, dates, numbers stored as text and placeholder values.
3. Remove duplicates, handle invalid values and flag outliers without destroying information.
4. Choose a missing-value strategy per column and justify it.
5. Validate the cleaned data with explicit checks and produce a cleaning report.
6. Organize cleaning as a pipeline of small, testable functions.

## Concept Recap

Real data is messy: missing values, inconsistent spellings, numbers stored as text, placeholders such as `not rated`, duplicates and impossible values. **Data cleaning** turns it into a dataset you can trust, and it often matters more for final model quality than the choice of algorithm. Chapter 3 describes the quality dimensions (completeness, validity, consistency, uniqueness, accuracy, timeliness), the three mechanisms of missingness (MCAR, MAR, MNAR), and outlier detection rules. The guiding principles: understand *why* a value is wrong before fixing it, prefer flagging to deleting, and document every decision.

This lesson uses `support_tickets_raw.csv`: the same 2,000 tickets as Lesson 1.6, corrupted the way real exports are corrupted. Because the clean version exists, the last step measures how well the cleaning recovered the truth, a luxury you never have in real projects.

| Term | Definition |
|---|---|
| **Placeholder value** | A fake value meaning "missing", such as `N/A`, `-`, `not rated`, `999` |
| **Structural missingness** | A value missing for a legitimate reason (an open ticket has no resolution time) |
| **Indicator column** | A boolean column recording that a value was missing or modified |
| **Coercion** | Converting values to a type, turning unconvertible values into missing values |

## Step 1: Profile Before You Clean

```python
import re
from pathlib import Path

import numpy as np
import pandas as pd

pd.set_option("display.width", 110)
pd.set_option("display.max_columns", 12)

raw = pd.read_csv("data/support_tickets_raw.csv")
print(raw.shape)
print(raw.columns.tolist())

profile = pd.DataFrame({
    "dtype": raw.dtypes.astype(str),
    "missing": raw.isna().sum(),
    "distinct": raw.nunique(),
})
print(profile)
print("exact duplicate rows:", raw.duplicated().sum())
print(raw["Channel "].value_counts().head(8).to_dict())
```

**Expected output**

```text
(2025, 15)
['Ticket ID', 'Created At', 'Customer ID', 'Plan', 'Country', 'Channel ', 'Category', 'Priority', 'Subject', 'Agent', 'Status', 'First Response (min)', 'Resolution (hours)', 'Satisfaction (1-5)', 'Refund Amount']
                        dtype  missing  distinct
Ticket ID                 str        0      2000
Created At                str        0      1968
Customer ID               str        0       661
Plan                      str        0         3
Country                   str        0        16
Channel                   str        0        16
Category                  str       82         5
Priority                  str       46         8
Subject                   str        0        30
Agent                     str        0        12
Status                    str        0         3
First Response (min)  float64       62       821
Resolution (hours)    float64      378       478
Satisfaction (1-5)        str      838         7
Refund Amount             str     1818       202
exact duplicate rows: 25
{'email': 588, 'chat': 424, 'phone': 206, 'web_form': 183, 'Email': 72, 'CHAT': 70, 'email ': 67, 'Chat': 66}
```

**How it works**

The profile already reveals most problems:

- Column names contain spaces, parentheses and a trailing space (`"Channel "`): unpleasant to use in code.
- `Created At` is text (`str`), not a date. `Satisfaction (1-5)` and `Refund Amount` are text too, which means some values are not numbers.
- `Channel ` has 16 distinct values for 4 real channels: inconsistent spellings.
- 25 rows are exact duplicates.
- `Resolution (hours)` is missing for 378 tickets, presumably because these tickets are not resolved yet (Step 7 checks this).

Write these findings down before writing any cleaning code. They are the requirements of your cleaning pipeline.

## Step 2: Normalize Column Names

```python
def to_snake_case(name: str) -> str:
    name = re.sub(r"[^\w]+", "_", name.strip().lower())
    return name.strip("_")


RENAME = {"agent": "agent_id", "first_response_min": "first_response_minutes",
          "satisfaction_1_5": "satisfaction", "refund_amount": "refund_eur"}


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=to_snake_case).rename(columns=RENAME)


df = clean_column_names(raw)
print(df.columns.tolist())
```

**Expected output**

```text
['ticket_id', 'created_at', 'customer_id', 'plan', 'country', 'channel', 'category', 'priority', 'subject', 'agent_id', 'status', 'first_response_minutes', 'resolution_hours', 'satisfaction', 'refund_eur']
```

**How it works**

- `to_snake_case` lowercases, replaces every run of non-word characters (spaces, parentheses, hyphens) by one underscore, and trims underscores. `rename` accepts a function and applies it to every column name.
- A second, explicit mapping gives a few columns the canonical names used everywhere else in the project. Automatic rules for the general case, explicit decisions for the important names.

## Step 3: Remove Duplicates

```python
def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    deduplicated = df.drop_duplicates()
    if not deduplicated["ticket_id"].is_unique:
        deduplicated = deduplicated.drop_duplicates(subset="ticket_id", keep="last")
    return deduplicated


before = len(df)
df = drop_duplicates(df)
print(f"rows: {before} -> {len(df)}; ticket_id unique: {df['ticket_id'].is_unique}")
```

**Expected output**

```text
rows: 2025 -> 2000; ticket_id unique: True
```

**How it works**

- Exact duplicates are removed first. Then the function checks the **business key** (`ticket_id`): if two different rows still share an identifier, it keeps the last one, assuming later exports are more recent.
- Always ask which columns define the identity of a record. Two rows can differ by a trailing space and still be the same ticket.

## Step 4: Normalize Categorical Labels

```python
CHANNELS = {"email", "chat", "phone", "web_form"}
CHANNEL_SYNONYMS = {"e-mail": "email", "phone call": "phone", "web form": "web_form",
                    "web-form": "web_form", "webform": "web_form"}
PRIORITY_ORDER = ["low", "medium", "high", "urgent"]


def normalize_labels(df: pd.DataFrame) -> pd.DataFrame:
    channel = df["channel"].str.strip().str.lower().replace(CHANNEL_SYNONYMS)
    unknown = set(channel.dropna().unique()) - CHANNELS
    if unknown:
        raise ValueError(f"unmapped channel values: {sorted(unknown)}")
    return df.assign(
        channel=channel.astype("category"),
        priority=pd.Categorical(df["priority"].str.strip().str.lower(),
                                categories=PRIORITY_ORDER, ordered=True),
        country=df["country"].str.strip().str.upper().astype("category"),
        category=df["category"].str.strip().str.lower().fillna("unknown").astype("category"),
        subject=df["subject"].str.strip().str.replace(r"\s+", " ", regex=True),
    )


df = normalize_labels(df)
print(df["channel"].value_counts().to_dict())
print(df["priority"].value_counts(dropna=False).to_dict())
print(df["country"].cat.categories.tolist())
```

**Expected output**

```text
{'email': 830, 'chat': 611, 'phone': 288, 'web_form': 271}
{'medium': 765, 'low': 714, 'high': 379, 'urgent': 96, nan: 46}
['DE', 'ES', 'FR', 'GB', 'IT', 'MA', 'NL', 'US']
```

**How it works**

- The standard sequence for text labels: strip spaces, lowercase, map known synonyms, then **check that nothing unexpected remains**. Raising an error on unmapped values is deliberate: next month's export may contain a new spelling, and you want to know rather than silently create a fifth channel.
- Missing categories become an explicit `"unknown"` label. For a categorical column, "unknown" is information (Chapter 3), and it keeps the rows in group-by results.
- Missing priorities are kept as missing (`nan` in the counts) rather than guessed. Inventing a priority would distort every analysis by priority. Step 7 adds an indicator column instead.
- The subject keeps its original case after trimming. A naive `.str.capitalize()` would turn `API returns error 500` into `Api returns error 500`. When a normalization can destroy information, normalize a **copy** for analysis (for example lowercase for keyword matching) and keep the original.

## Step 5: Parse Dates

```python
def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    parsed = pd.to_datetime(df["created_at"], format="mixed", errors="coerce")
    failures = df.loc[parsed.isna() & df["created_at"].notna(), "created_at"]
    print("unparseable date values:", failures.value_counts().to_dict())
    return df.assign(created_at=parsed)


df = parse_dates(df)
print(df["created_at"].dtype, df["created_at"].min(), "->", df["created_at"].max())
```

**Expected output**

```text
unparseable date values: {'not available': 22}
datetime64[us] 2026-01-05 10:12:00 -> 2026-03-30 06:34:00
```

**How it works**

- `format="mixed"` lets pandas infer the format of each value separately, which handles the two formats present in this export (`2026-01-05 11:46:00` and `2026/01/05 10:12`).
- `errors="coerce"` turns unparseable values into `NaT` (missing) instead of raising. Coercion is only safe if you **look at what was coerced**: the function prints the failures, and they are all the placeholder `not available`, as expected.
- Mixed formats can be ambiguous: `03/04/2026` is March 4th in the United States and April 3rd in most of Europe. When a column might contain such dates, parse each known format explicitly with `format=` and `dayfirst=`, and never let a library guess.

## Step 6: Parse Numbers Stored as Text

```python
def parse_money(text: pd.Series) -> pd.Series:
    """'€1,234.50' or '31.50 EUR' -> 1234.5 / 31.5; empty -> NaN."""
    digits = text.str.replace(r"[^\d.]", "", regex=True)
    return pd.to_numeric(digits.replace("", np.nan), errors="coerce")


def parse_numbers(df: pd.DataFrame) -> pd.DataFrame:
    satisfaction = pd.to_numeric(df["satisfaction"], errors="coerce")
    invalid_score = satisfaction.notna() & ~satisfaction.between(1, 5)
    print("satisfaction placeholders:", df.loc[satisfaction.isna() & df["satisfaction"].notna(), "satisfaction"].unique().tolist())
    print("satisfaction out of range:", satisfaction[invalid_score].unique().tolist(), "x", int(invalid_score.sum()))
    return df.assign(
        satisfaction=satisfaction.mask(invalid_score).astype("Int64"),
        refund_eur=parse_money(df["refund_eur"]),
    )


print(parse_money(pd.Series(["€1,234.50", "31.50 EUR", ""])).tolist())
df = parse_numbers(df)
print(df[["satisfaction", "refund_eur"]].describe().round(2))
```

**Expected output**

```text
[1234.5, 31.5, nan]
satisfaction placeholders: ['not rated']
satisfaction out of range: [9.0] x 14
       satisfaction  refund_eur
count        1084.0      204.00
mean           4.08       50.88
std            0.89       55.47
min             1.0        2.12
25%             3.0       17.24
50%             4.0       31.54
75%             5.0       62.46
max             5.0      422.88
```

**How it works**

- `parse_money` removes everything except digits and the decimal point, then converts. Test such helpers on a handful of representative values first, as the first `print` does.
- `pd.to_numeric(errors="coerce")` turns `not rated` into `NaN`. The function prints which non-numeric values were coerced, so a new placeholder never disappears silently.
- A score of 9 on a 1 to 5 scale is **invalid**, not an outlier: it is impossible. `mask` replaces invalid values by missing values. The result becomes a nullable `Int64` column.
- This `parse_money` is correct for this export, where the decimal separator is always a dot. In data from several countries, `1.234,50` (European format) would be parsed as `1.23450`. Always check which conventions your sources use.

## Step 7: Invalid Values, Outliers and Missing Values

```python
def fix_response_times(df: pd.DataFrame) -> pd.DataFrame:
    minutes = df["first_response_minutes"]
    impossible = (minutes < 0) | (minutes >= 99_999)
    clean_minutes = minutes.mask(impossible)
    q1, q3 = clean_minutes.quantile([0.25, 0.75])
    upper = q3 + 1.5 * (q3 - q1)
    print(f"impossible values removed: {int(impossible.sum())}; IQR upper bound: {upper:.1f} min")
    return df.assign(
        first_response_minutes=clean_minutes,
        first_response_was_invalid=impossible,
        first_response_is_outlier=clean_minutes > upper,
    )


def add_missing_indicators(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(
        is_rated=df["satisfaction"].notna(),
        priority_missing=df["priority"].isna(),
    )


df = fix_response_times(df)
df = add_missing_indicators(df)
print(df[["first_response_was_invalid", "first_response_is_outlier", "is_rated", "priority_missing"]].sum())

resolved = df["status"] == "resolved"
print("resolution time missing for resolved tickets:", int(df.loc[resolved, "resolution_hours"].isna().sum()))
print("resolution time present for unresolved tickets:", int(df.loc[~resolved, "resolution_hours"].notna().sum()))
print("rated share, resolved tickets:", round(df.loc[resolved, "is_rated"].mean(), 3))
```

**Expected output**

```text
impossible values removed: 30; IQR upper bound: 105.7 min
first_response_was_invalid      30
first_response_is_outlier      123
is_rated                      1084
priority_missing                46
dtype: int64
resolution time missing for resolved tickets: 0
resolution time present for unresolved tickets: 0
rated share, resolved tickets: 0.667
```

**How it works**

- **Impossible values** (negative durations, the `99999` placeholder) are replaced by missing values, and an indicator column records that they were invalid. They carry no information about the real duration.
- **Outliers** according to the IQR rule are **flagged, not removed**. A 300-minute first response is plausible and important: it is exactly the kind of ticket that produces angry customers. Deleting it would make the support team look better than it is.
- `resolution_hours` is missing for every unresolved ticket and present for every resolved one: this is **structural missingness**, which is correct and must not be imputed.
- Only about two thirds of resolved tickets have a satisfaction score. The Week 1 data was generated so that unhappy customers answer less often (missing not at random), so the average score of rated tickets **overestimates** real satisfaction. The indicator column `is_rated` keeps this visible. No imputation can fix this bias; only better data collection can.
- Notice what was **not** done: missing first-response times were not imputed. For reporting, a missing value should stay missing. Imputation is a modeling decision, made later on training data only (Chapter 7).

## Step 8: Validate the Result

```python
def validate(df: pd.DataFrame) -> list[str]:
    problems: list[str] = []
    checks = {
        "ticket_id unique": df["ticket_id"].is_unique,
        "channel values": set(df["channel"].dropna().unique()) <= CHANNELS,
        "created_at mostly parsed": df["created_at"].notna().mean() > 0.98,
        "satisfaction in 1-5": df["satisfaction"].dropna().between(1, 5).all(),
        "no negative durations": (df["first_response_minutes"].dropna() >= 0).all(),
        "resolution only when resolved": df.loc[df["status"] != "resolved", "resolution_hours"].isna().all(),
        "refunds positive": (df["refund_eur"].dropna() > 0).all(),
    }
    for name, passed in checks.items():
        if not passed:
            problems.append(name)
    return problems


print("validation problems:", validate(df))
```

**Expected output**

```text
validation problems: []
```

**How it works**

- Each check expresses a rule from the profiling step. The function returns the list of failed checks instead of stopping at the first one, like Pydantic's errors.
- Run these checks every time new data arrives, in tests and in production pipelines. Data that was clean last month may not be clean today. Dedicated libraries (such as Pandera or Great Expectations) offer the same idea with richer reports.

## Step 9: The Complete Pipeline and the Cleaning Report

```python
def clean_tickets(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    report = {"raw_rows": len(raw_df)}
    cleaned = (
        raw_df.pipe(clean_column_names)
        .pipe(drop_duplicates)
        .pipe(normalize_labels)
        .pipe(parse_dates)
        .pipe(parse_numbers)
        .pipe(fix_response_times)
        .pipe(add_missing_indicators)
        .sort_values("created_at")
        .reset_index(drop=True)
    )
    report |= {
        "clean_rows": len(cleaned),
        "duplicates_removed": len(raw_df) - len(cleaned),
        "dates_unparseable": int(cleaned["created_at"].isna().sum()),
        "invalid_response_times": int(cleaned["first_response_was_invalid"].sum()),
        "response_time_outliers_flagged": int(cleaned["first_response_is_outlier"].sum()),
        "missing_priority": int(cleaned["priority_missing"].sum()),
        "unknown_category": int((cleaned["category"] == "unknown").sum()),
    }
    problems = validate(cleaned)
    if problems:
        raise ValueError(f"validation failed: {problems}")
    return cleaned, report


cleaned, report = clean_tickets(pd.read_csv("data/support_tickets_raw.csv"))
for key, value in report.items():
    print(f"{key:<32}{value:>6}")
Path("output").mkdir(exist_ok=True)
cleaned.to_parquet("output/support_tickets_clean.parquet", index=False)
```

**Expected output**

```text
unparseable date values: {'not available': 22}
satisfaction placeholders: ['not rated']
satisfaction out of range: [9.0] x 14
impossible values removed: 30; IQR upper bound: 105.7 min
raw_rows                          2025
clean_rows                        2000
duplicates_removed                  25
dates_unparseable                   22
invalid_response_times              30
response_time_outliers_flagged     123
missing_priority                    46
unknown_category                    82
```

**How it works**

- The pipeline is the sequence of the functions written above, connected with `pipe`. Each function is small and testable on its own; the pipeline reads like the list of decisions.
- The **cleaning report** counts what each step did. Save it next to the data: when someone asks why there are 2,000 tickets instead of 2,025, the answer is written down.
- The pipeline raises an error if validation fails, so bad data never reaches the next stage silently. (The `print` statements inside some steps are useful while developing; in production code they would be `logging` calls.)

## Step 10: How Much Truth Did Cleaning Recover?

```python
truth = pd.read_csv("data/support_tickets.csv", parse_dates=["created_at"])
compared = cleaned.merge(truth, on="ticket_id", suffixes=("", "_true"), validate="one_to_one")


def agreement(column: str) -> float:
    known = compared[column].notna() & (compared[column].astype(str) != "unknown")
    both = known & compared[f"{column}_true"].notna()
    left = compared.loc[both, column].astype(str)
    right = compared.loc[both, f"{column}_true"].astype(str)
    return float((left == right).mean())


for column in ["channel", "priority", "category", "country", "created_at"]:
    print(f"{column:<12} agreement where both known: {agreement(column):.3f}")

recovered_scores = (compared["satisfaction"].astype("Float64") == compared["satisfaction_true"]).sum()
print("satisfaction scores recovered:", int(recovered_scores), "of", int(truth["satisfaction"].notna().sum()))
```

**Expected output**

```text
channel      agreement where both known: 1.000
priority     agreement where both known: 1.000
category     agreement where both known: 1.000
country      agreement where both known: 1.000
created_at   agreement where both known: 1.000
satisfaction scores recovered: 1084 of 1090
```

**How it works**

- Wherever a value could be read, the cleaning reproduced the true value exactly: label normalization and date parsing were lossless. (`unknown` categories are excluded from the comparison: they are honest "we do not know" labels, not errors.)
- Almost every satisfaction score was recovered, because in this export most problems were **representation** problems: `not rated` was written only where the score was already missing. What could **not** be recovered is what the export destroyed: 6 real scores overwritten by the impossible value `9`, 22 unreadable dates and 30 invalid response times. Cleaning can fix representation; it cannot invent information. Real exports are often less kind, which is why fixing data quality at the source is worth the effort when you can.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Cleaning without profiling first | Problems discovered weeks later in model results | Profile dtypes, missing values, distinct values and duplicates first |
| `errors="coerce"` without checking what was coerced | Valid data silently turned into missing values | Print or count coerced values every time |
| Deleting outliers automatically | Biased statistics; the most important cases disappear | Investigate; flag; remove only impossible values |
| Imputing structural missingness | Fake resolution times for open tickets | Understand *why* a value is missing before handling it |
| Imputing with statistics of the full dataset before a train/test split | Data leakage, optimistic model scores | Impute inside the modeling pipeline, fitted on training data (Week 2) |
| One giant cleaning function or notebook cell | Impossible to test or reuse | Small functions, one decision each, connected with `pipe` |
| No record of cleaning decisions | Nobody can explain the numbers | Cleaning report, comments, versioned code |

## Best Practices

- Profile, decide, clean, validate, report: in that order.
- Fail loudly on unexpected values (new spellings, new placeholders) instead of guessing.
- Flag rather than delete; add indicator columns when you modify or remove information.
- Keep raw data untouched and write cleaned data to a new file (Parquet).
- Make the cleaning code a tested function that runs on every new export, not a one-time notebook.

## Real-World Use Cases

- **RAG ingestion** (Week 7): documents must be deduplicated, normalized (whitespace, encodings, boilerplate removed) and validated before chunking. Duplicate documents produce duplicate retrieval results.
- **Evaluation datasets** (Week 13): an evaluation set with duplicate or mislabeled examples gives misleading scores.
- **Training data** for classical models (Week 2): missing-value strategies and outlier handling directly change model behavior.

## Knowledge Check

1. **KC 1.7.1** Why does `normalize_labels` raise an error on unmapped channel values instead of keeping them?
2. **KC 1.7.2** Why are IQR outliers flagged rather than removed in this dataset?
3. **KC 1.7.3** Explain why the average satisfaction of rated tickets probably overestimates true satisfaction here.
4. **KC 1.7.4** What is the risk of `pd.to_datetime(..., format="mixed")` with dates like `03/04/2026`?
5. **KC 1.7.5** Why should missing values not be imputed in a cleaning pipeline used for reporting?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md)

## Further Reading

- [pandas: Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html) - `NaN`, `NA`, nullable types and filling strategies.
- [pandas: Working with text data](https://pandas.pydata.org/docs/user_guide/text.html) - all `.str` methods and the string dtype.
- [Tidy Data (Hadley Wickham)](https://vita.had.co.nz/papers/tidy-data.pdf) - the classic paper on organizing data for analysis.

> **Verification note:** every code block was executed on 2026-12-01 with pandas 3.1.2 and NumPy 2.5.5; the outputs shown are the real outputs.
