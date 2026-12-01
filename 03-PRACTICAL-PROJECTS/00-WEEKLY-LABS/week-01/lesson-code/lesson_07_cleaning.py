"""Runnable code of 07-data-cleaning-and-preprocessing.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_07_cleaning.py
"""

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

def to_snake_case(name: str) -> str:
    name = re.sub(r"[^\w]+", "_", name.strip().lower())
    return name.strip("_")


RENAME = {"agent": "agent_id", "first_response_min": "first_response_minutes",
          "satisfaction_1_5": "satisfaction", "refund_amount": "refund_eur"}


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=to_snake_case).rename(columns=RENAME)


df = clean_column_names(raw)
print(df.columns.tolist())

def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    deduplicated = df.drop_duplicates()
    if not deduplicated["ticket_id"].is_unique:
        deduplicated = deduplicated.drop_duplicates(subset="ticket_id", keep="last")
    return deduplicated


before = len(df)
df = drop_duplicates(df)
print(f"rows: {before} -> {len(df)}; ticket_id unique: {df['ticket_id'].is_unique}")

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

def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    parsed = pd.to_datetime(df["created_at"], format="mixed", errors="coerce")
    failures = df.loc[parsed.isna() & df["created_at"].notna(), "created_at"]
    print("unparseable date values:", failures.value_counts().to_dict())
    return df.assign(created_at=parsed)


df = parse_dates(df)
print(df["created_at"].dtype, df["created_at"].min(), "->", df["created_at"].max())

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
