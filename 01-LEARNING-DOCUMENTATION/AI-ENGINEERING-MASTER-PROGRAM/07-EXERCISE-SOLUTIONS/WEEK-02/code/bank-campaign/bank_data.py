"""Download, load and clean the UCI Bank Marketing data (bank-additional-full.csv).

Moro, S., Cortez, P. and Rita, P. (2014). A data-driven approach to predict the success
of bank telemarketing. Decision Support Systems, 62, 22-31. UCI dataset DOI 10.24432/C5K306.
"""

from __future__ import annotations

import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

URL = "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
DATA = Path(__file__).resolve().parent / "data" / "bank-additional-full.csv"
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]

CLIENT_CATEGORICAL = ["job", "marital", "education", "default", "housing", "loan", "contact",
                      "day_of_week", "poutcome"]
CLIENT_NUMERIC = ["age", "campaign", "pdays", "previous"]
CONTEXT = ["emp.var.rate", "cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed"]
LEAKY = ["duration"]  # known only after the call: never a feature


def download(destination: Path = DATA) -> Path:
    """Download the archive and extract bank-additional-full.csv (a zip inside a zip)."""
    if destination.exists():
        return destination
    with urllib.request.urlopen(URL, timeout=120) as response:
        outer = zipfile.ZipFile(io.BytesIO(response.read()))
    inner = zipfile.ZipFile(io.BytesIO(outer.read("bank-additional.zip")))
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(inner.read("bank-additional/bank-additional-full.csv"))
    return destination


def add_period(df: pd.DataFrame) -> pd.DataFrame:
    """Rebuild the contact year and month from the row order.

    The file is ordered by date, from May 2008 to November 2010, but only the month is
    recorded. Each time the month number goes down (for example from December to March),
    a new year starts.
    """
    month = df["month"].map({name: number for number, name in enumerate(MONTHS, start=1)})
    if month.isna().any():
        raise ValueError(f"unexpected month values: {sorted(df.loc[month.isna(), 'month'].unique())}")
    year = 2008 + (month.diff() < 0).cumsum()
    return df.assign(year=year.astype(int), period=pd.PeriodIndex.from_fields(year=year, month=month, freq="M"))


def clean(raw: pd.DataFrame) -> pd.DataFrame:
    """Remove exact duplicates, add the period, encode the target and the pdays sentinel."""
    df = raw.drop_duplicates().reset_index(drop=True)
    df = add_period(df)
    return df.assign(
        subscribed=(df["y"] == "yes").astype(int),
        pdays=df["pdays"].replace(999, np.nan),  # 999 means "never contacted before"
    ).drop(columns=["y"])


def load_bank(path: Path = DATA) -> pd.DataFrame:
    return clean(pd.read_csv(path, sep=";"))
