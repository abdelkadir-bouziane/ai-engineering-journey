"""The cleaning pipeline of Lesson 1.7 as an importable module (used by Exercises 1.7.x and 1.8.3).

Differences with the lesson script: logging instead of print, and a configurable
set of channels and date formats, so that new exports can be handled (Exercise 1.7.2).
"""

from __future__ import annotations

import logging
import re
from collections.abc import Iterable

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

CHANNELS = frozenset({"email", "chat", "phone", "web_form"})
CHANNEL_SYNONYMS = {"e-mail": "email", "phone call": "phone", "web form": "web_form",
                    "web-form": "web_form", "webform": "web_form"}
PRIORITY_ORDER = ["low", "medium", "high", "urgent"]
RENAME = {"agent": "agent_id", "first_response_min": "first_response_minutes",
          "satisfaction_1_5": "satisfaction", "refund_amount": "refund_eur"}


def to_snake_case(name: str) -> str:
    return re.sub(r"[^\w]+", "_", name.strip().lower()).strip("_")


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns=to_snake_case).rename(columns=RENAME)


def drop_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    deduplicated = df.drop_duplicates()
    if not deduplicated["ticket_id"].is_unique:
        deduplicated = deduplicated.drop_duplicates(subset="ticket_id", keep="last")
    return deduplicated


def normalize_channel(series: pd.Series, allowed: Iterable[str] = CHANNELS) -> pd.Series:
    channel = series.str.strip().str.lower().replace(CHANNEL_SYNONYMS)
    unknown = set(channel.dropna().unique()) - set(allowed)
    if unknown:
        raise ValueError(f"unmapped channel values: {sorted(unknown)}")
    return channel.astype("category")


def normalize_labels(df: pd.DataFrame, channels: Iterable[str] = CHANNELS) -> pd.DataFrame:
    return df.assign(
        channel=normalize_channel(df["channel"], channels),
        priority=pd.Categorical(df["priority"].str.strip().str.lower(),
                                categories=PRIORITY_ORDER, ordered=True),
        country=df["country"].str.strip().str.upper().astype("category"),
        category=df["category"].str.strip().str.lower().fillna("unknown").astype("category"),
        subject=df["subject"].str.strip().str.replace(r"\s+", " ", regex=True),
    )


def parse_dates(df: pd.DataFrame, formats: Iterable[str] | None = None) -> pd.DataFrame:
    """Parse created_at; with `formats`, try each explicit format in order (no guessing)."""
    raw = df["created_at"]
    if formats is None:
        parsed = pd.to_datetime(raw, format="mixed", errors="coerce")
    else:
        parsed = pd.Series(pd.NaT, index=raw.index, dtype="datetime64[us]")
        for fmt in formats:
            missing = parsed.isna()
            parsed[missing] = pd.to_datetime(raw[missing], format=fmt, errors="coerce")
    failures = raw[parsed.isna() & raw.notna()]
    if not failures.empty:
        logger.warning("unparseable dates: %s", failures.value_counts().to_dict())
    return df.assign(created_at=parsed)


def parse_money(text: pd.Series) -> pd.Series:
    digits = text.str.replace(r"[^\d.]", "", regex=True)
    return pd.to_numeric(digits.replace("", np.nan), errors="coerce")


def parse_numbers(df: pd.DataFrame) -> pd.DataFrame:
    satisfaction = pd.to_numeric(df["satisfaction"], errors="coerce")
    invalid = satisfaction.notna() & ~satisfaction.between(1, 5)
    return df.assign(
        satisfaction=satisfaction.mask(invalid).astype("Int64"),
        refund_eur=parse_money(df["refund_eur"].astype("string")),
    )


def fix_response_times(df: pd.DataFrame) -> pd.DataFrame:
    minutes = df["first_response_minutes"]
    impossible = (minutes < 0) | (minutes >= 99_999)
    clean = minutes.mask(impossible)
    q1, q3 = clean.quantile([0.25, 0.75])
    return df.assign(
        first_response_minutes=clean,
        first_response_was_invalid=impossible,
        first_response_is_outlier=clean > q3 + 1.5 * (q3 - q1),
        is_rated=df["satisfaction"].notna(),
    )


def clean_tickets(
    raw: pd.DataFrame,
    channels: Iterable[str] = CHANNELS,
    date_formats: Iterable[str] | None = None,
) -> pd.DataFrame:
    return (
        raw.pipe(clean_column_names)
        .pipe(drop_duplicates)
        .pipe(normalize_labels, channels)
        .pipe(parse_dates, date_formats)
        .pipe(parse_numbers)
        .pipe(fix_response_times)
        .sort_values("created_at")
        .reset_index(drop=True)
    )
