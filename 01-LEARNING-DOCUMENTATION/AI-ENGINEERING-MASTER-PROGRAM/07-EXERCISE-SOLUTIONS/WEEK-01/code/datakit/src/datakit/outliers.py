"""Outlier detection. These functions flag values; they never delete anything."""

from __future__ import annotations

from typing import Literal

import pandas as pd


def iqr_bounds(series: pd.Series, k: float = 1.5) -> tuple[float, float]:
    """Return (lower, upper) bounds of the interquartile-range rule, ignoring missing values."""
    values = series.dropna()
    if values.empty:
        raise ValueError("cannot compute IQR bounds of an empty series")
    q1, q3 = float(values.quantile(0.25)), float(values.quantile(0.75))
    spread = q3 - q1
    return q1 - k * spread, q3 + k * spread


def flag_outliers(
    series: pd.Series,
    method: Literal["iqr", "zscore"] = "iqr",
    threshold: float | None = None,
) -> pd.Series:
    """Boolean mask of outliers. Missing values are never flagged.

    - "iqr": outside the IQR bounds (threshold = k, default 1.5)
    - "zscore": more than `threshold` standard deviations from the mean (default 3.0)
    """
    if method == "iqr":
        lower, upper = iqr_bounds(series, 1.5 if threshold is None else threshold)
        flags = (series < lower) | (series > upper)
    elif method == "zscore":
        std = series.std()
        if pd.isna(std) or std == 0:
            return pd.Series(False, index=series.index)
        flags = ((series - series.mean()) / std).abs() > (3.0 if threshold is None else threshold)
    else:
        raise ValueError(f"unknown method {method!r}")
    return flags.fillna(False).astype(bool)
