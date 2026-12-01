"""Tests for the bank campaign project. Run: uv run pytest"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from bank_data import DATA, add_period, clean, load_bank
from modeling import precision_at_k, precision_at_top_share, within_period_auc


def raw_rows(months: list[str], pdays: list[int] | None = None) -> pd.DataFrame:
    n = len(months)
    return pd.DataFrame({"month": months, "pdays": pdays or [999] * n,
                         "y": ["no", "yes"] * (n // 2) + ["no"] * (n % 2), "age": range(30, 30 + n)})


def test_add_period_starts_a_new_year_when_the_month_goes_down() -> None:
    df = add_period(raw_rows(["may", "may", "dec", "mar", "nov", "mar"]))
    assert df["year"].tolist() == [2008, 2008, 2008, 2009, 2009, 2010]
    assert str(df["period"].iloc[3]) == "2009-03"


def test_add_period_rejects_unknown_months() -> None:
    with pytest.raises(ValueError, match="unexpected month"):
        add_period(raw_rows(["may", "mai"]))


def test_clean_removes_duplicates_and_encodes_target_and_sentinel() -> None:
    raw = raw_rows(["may", "jun", "jul"], pdays=[999, 6, 999])
    raw = pd.concat([raw, raw.iloc[[1]]], ignore_index=True)  # one exact duplicate
    df = clean(raw)
    assert len(df) == 3
    assert df["subscribed"].tolist() == [0, 1, 0]
    assert df["pdays"].isna().tolist() == [True, False, True]
    assert "y" not in df.columns


def test_precision_at_k() -> None:
    assert precision_at_k([1, 0, 1, 0], [0.9, 0.8, 0.7, 0.1], 2) == 0.5
    assert precision_at_top_share([1] + [0] * 9, np.linspace(1, 0, 10), 0.1) == 1.0
    with pytest.raises(ValueError):
        precision_at_k([1], [0.5], 0)


def test_within_period_auc_ignores_differences_between_periods() -> None:
    # Inside each period the scores rank perfectly, but period B has higher scores overall.
    y = [0, 1] * 100 + [0, 1] * 100
    scores = [0.1, 0.2] * 100 + [0.8, 0.9] * 100
    periods = ["A"] * 200 + ["B"] * 200
    auc, used = within_period_auc(y, scores, periods)
    assert auc == 1.0 and used == 2
    with pytest.raises(ValueError):
        within_period_auc([0, 1], [0.1, 0.2], ["A", "A"])  # fewer than 100 rows


@pytest.mark.skipif(not DATA.exists(), reason="run download() first")
def test_real_file() -> None:
    bank = load_bank()
    assert len(bank) == 41176
    assert bank["year"].value_counts().sort_index().tolist() == [27682, 11436, 2058]
    assert str(bank["period"].iloc[0]) == "2008-05" and str(bank["period"].iloc[-1]) == "2010-11"
    assert bank["subscribed"].mean() == pytest.approx(0.113, abs=0.001)


def test_lift_at_top_share() -> None:
    from modeling import lift_at_top_share

    # 20% positives overall; the top 10% (1 client of 10) is a positive: lift 1 / 0.2 = 5
    assert lift_at_top_share([1, 0, 0, 0, 0, 1, 0, 0, 0, 0], [0.9] + [0.1] * 9, 0.1) == pytest.approx(5.0)
