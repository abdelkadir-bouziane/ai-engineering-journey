from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from datakit import clean_column_names, missing_report, standardize_missing, to_snake_case


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("First Response (min)", "first_response_min"),
        ("Channel ", "channel"),
        ("ticketID", "ticket_id"),
        ("Satisfaction (1-5)", "satisfaction_1_5"),
        ("already_snake", "already_snake"),
        ("  weird--name!! ", "weird_name"),
    ],
)
def test_to_snake_case(raw: str, expected: str) -> None:
    assert to_snake_case(raw) == expected


def test_clean_column_names_applies_explicit_renames() -> None:
    df = pd.DataFrame(columns=["Ticket ID", "Agent"])
    assert clean_column_names(df, {"agent": "agent_id"}).columns.tolist() == [
        "ticket_id",
        "agent_id",
    ]


def test_clean_column_names_rejects_collisions() -> None:
    df = pd.DataFrame(columns=["Price", "price "])
    with pytest.raises(ValueError, match="collide"):
        clean_column_names(df)


def test_standardize_missing_only_touches_placeholders() -> None:
    df = pd.DataFrame({"score": ["4", " N/A ", "not rated", "5"], "n": [1, 2, 3, 4]})
    result = standardize_missing(df)
    assert result["score"].isna().tolist() == [False, True, True, False]
    assert result["n"].tolist() == [1, 2, 3, 4]
    assert df["score"].isna().sum() == 0  # the input is not modified


def test_missing_report_sorted_worst_first() -> None:
    df = pd.DataFrame({"a": [1, np.nan, np.nan], "b": [1, 2, np.nan], "c": [1, 2, 3]})
    report = missing_report(df)
    assert report.index.tolist() == ["a", "b", "c"]
    assert report.loc["a", "share"] == pytest.approx(0.6667)
