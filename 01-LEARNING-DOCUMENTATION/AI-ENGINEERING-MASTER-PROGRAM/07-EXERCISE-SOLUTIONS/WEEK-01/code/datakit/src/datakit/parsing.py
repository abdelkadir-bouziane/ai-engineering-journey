"""Parsers for values that arrive as text: numbers, booleans, dates and labels."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Literal

import pandas as pd

TRUE_VALUES: frozenset[str] = frozenset({"true", "t", "yes", "y", "1"})
FALSE_VALUES: frozenset[str] = frozenset({"false", "f", "no", "n", "0"})


class UnknownLabelError(ValueError):
    """Raised when a categorical column contains values outside the allowed set."""

    def __init__(self, column: str, values: list[str]) -> None:
        super().__init__(f"{column}: unexpected values {values}")
        self.column = column
        self.values = values


def parse_number(series: pd.Series, decimal: Literal[".", ","] = ".") -> pd.Series:
    """Parse numbers stored as text: '€1,234.50', '31.50 EUR', '-12', '45%'.

    With decimal=",", European formats such as '1.234,50 €' are parsed.
    Values that cannot be parsed become NaN. Numeric input is returned as float.
    """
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


def parse_bool(
    series: pd.Series,
    true_values: Iterable[str] = TRUE_VALUES,
    false_values: Iterable[str] = FALSE_VALUES,
) -> pd.Series:
    """Parse 't'/'f', 'yes'/'no', '1'/'0' and similar into a nullable boolean column."""
    truthy = {v.lower() for v in true_values}
    falsy = {v.lower() for v in false_values}
    text = series.astype("string").str.strip().str.lower()
    result = pd.Series(pd.NA, index=series.index, dtype="boolean")
    result[text.isin(truthy).fillna(False).astype(bool)] = True
    result[text.isin(falsy).fillna(False).astype(bool)] = False
    return result


def parse_datetime(series: pd.Series, formats: Iterable[str] | None = None) -> pd.Series:
    """Parse dates, trying each explicit format in order; unparseable values become NaT.

    Without formats, pandas infers the format of each value ("mixed"), which is
    convenient but can be ambiguous for values such as 03/04/2026.
    """
    if formats is None:
        return pd.to_datetime(series, format="mixed", errors="coerce")
    result = pd.Series(pd.NaT, index=series.index, dtype="datetime64[us]")
    for fmt in formats:
        missing = result.isna()
        if not missing.any():
            break
        parsed = pd.to_datetime(series[missing], format=fmt, errors="coerce")
        result[missing] = parsed.astype("datetime64[us]")
    return result


def normalize_labels(
    series: pd.Series,
    synonyms: Mapping[str, str] | None = None,
    allowed: Iterable[str] | None = None,
) -> pd.Series:
    """Strip, lowercase and map synonyms; raise UnknownLabelError for values outside `allowed`."""
    text = series.astype("string").str.strip().str.lower().str.replace(r"\s+", " ", regex=True)
    if synonyms:
        text = text.replace({k.lower(): v for k, v in synonyms.items()})
    if allowed is not None:
        allowed_set = set(allowed)
        unexpected = sorted(set(text.dropna().unique()) - allowed_set)
        if unexpected:
            raise UnknownLabelError(str(series.name), [str(v) for v in unexpected])
    return text.astype("category")
