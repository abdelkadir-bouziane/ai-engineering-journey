"""Missing-value utilities: turn placeholders into real missing values, and report them."""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd

DEFAULT_PLACEHOLDERS: frozenset[str] = frozenset(
    {
        "",
        "n/a",
        "na",
        "nan",
        "null",
        "none",
        "-",
        "--",
        "?",
        "unknown",
        "not available",
        "not rated",
    }
)


def standardize_missing(
    df: pd.DataFrame,
    placeholders: Iterable[str] = DEFAULT_PLACEHOLDERS,
    columns: Iterable[str] | None = None,
) -> pd.DataFrame:
    """Replace placeholder strings (case and surrounding spaces ignored) by missing values.

    Only text columns are changed. Returns a new DataFrame.
    """
    normalized = {p.strip().lower() for p in placeholders}
    targets = list(columns) if columns is not None else list(df.columns)
    result = df.copy()
    for column in targets:
        series = result[column]
        if not (pd.api.types.is_string_dtype(series) or series.dtype == object):
            continue
        is_placeholder = series.astype("string").str.strip().str.lower().isin(normalized)
        result[column] = series.mask(is_placeholder.fillna(False).astype(bool), np.nan)
    return result


def missing_report(df: pd.DataFrame) -> pd.DataFrame:
    """Count and share of missing values per column, worst columns first."""
    missing = df.isna().sum()
    report = pd.DataFrame({"missing": missing, "share": (missing / max(len(df), 1)).round(4)})
    return report.sort_values(["missing"], ascending=False)
