from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from datakit import (
    UnknownLabelError,
    flag_outliers,
    iqr_bounds,
    normalize_labels,
    parse_bool,
    parse_datetime,
    parse_number,
)


def test_parse_number_dot_decimal() -> None:
    values = pd.Series(["€1,234.50", "31.50 EUR", "$75.81", "-12", "", None, "abc"])
    result = parse_number(values)
    assert result.tolist()[:5] == [1234.5, 31.5, 75.81, -12.0, pytest.approx(np.nan, nan_ok=True)]
    assert result.isna().tolist() == [False, False, False, False, True, True, True]


def test_parse_number_comma_decimal() -> None:
    assert parse_number(pd.Series(["1.234,50 €", "12,5"]), decimal=",").tolist() == [1234.5, 12.5]


def test_parse_number_keeps_numeric_input() -> None:
    assert parse_number(pd.Series([1, 2])).dtype == "float64"


def test_parse_bool() -> None:
    result = parse_bool(pd.Series(["t", "F", " yes ", "0", "maybe", None]))
    assert result.tolist() == [True, False, True, False, pd.NA, pd.NA]
    assert str(result.dtype) == "boolean"


def test_parse_datetime_with_explicit_formats_in_order() -> None:
    values = pd.Series(["2026-01-05 10:00:00", "05/01/2026 09:00", "not available"])
    result = parse_datetime(values, formats=["%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M"])
    assert result.iloc[0] == pd.Timestamp("2026-01-05 10:00")
    assert result.iloc[1] == pd.Timestamp("2026-01-05 09:00")  # day first, as declared
    assert pd.isna(result.iloc[2])


def test_parse_datetime_mixed() -> None:
    result = parse_datetime(pd.Series(["2026-01-05 11:46:00", "2026/01/05 10:12"]))
    assert result.notna().all()


def test_normalize_labels_maps_synonyms() -> None:
    series = pd.Series([" Email", "E-mail", "CHAT", None], name="channel")
    result = normalize_labels(series, {"e-mail": "email"}, allowed={"email", "chat"})
    assert result.tolist()[:3] == ["email", "email", "chat"]
    assert result.dtype == "category"


def test_normalize_labels_rejects_unknown_values() -> None:
    with pytest.raises(UnknownLabelError) as info:
        normalize_labels(pd.Series(["email", "sms"], name="channel"), allowed={"email"})
    assert info.value.values == ["sms"]


def test_iqr_bounds_and_flags() -> None:
    series = pd.Series([10, 11, 12, 13, 14, 100, np.nan])
    lower, upper = iqr_bounds(series)
    assert lower < 10 < 14 < upper < 100
    assert flag_outliers(series).tolist() == [False] * 5 + [True, False]


def test_zscore_handles_constant_series() -> None:
    assert not flag_outliers(pd.Series([5.0, 5.0, 5.0]), method="zscore").any()


def test_iqr_bounds_empty_series_raises() -> None:
    with pytest.raises(ValueError):
        iqr_bounds(pd.Series([np.nan]))
