"""Column-name utilities."""

from __future__ import annotations

import re
from collections.abc import Mapping

import pandas as pd

_NON_WORD = re.compile(r"[^0-9a-zA-Z]+")
_CAMEL_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def to_snake_case(name: str) -> str:
    """Convert any column name to snake_case.

    >>> to_snake_case("First Response (min)")
    'first_response_min'
    >>> to_snake_case("ticketID")
    'ticket_id'
    """
    name = _CAMEL_BOUNDARY.sub("_", name.strip())
    name = _NON_WORD.sub("_", name).strip("_").lower()
    return re.sub(r"_+", "_", name)


def clean_column_names(df: pd.DataFrame, rename: Mapping[str, str] | None = None) -> pd.DataFrame:
    """Return a copy with snake_case column names, then apply explicit renames.

    Raises ValueError if two columns end up with the same name, because silently
    merging or overwriting columns is a data-loss bug.
    """
    new_names = [to_snake_case(str(column)) for column in df.columns]
    if rename:
        new_names = [rename.get(name, name) for name in new_names]
    duplicates = sorted({name for name in new_names if new_names.count(name) > 1})
    if duplicates:
        raise ValueError(f"column names collide after cleaning: {duplicates}")
    result = df.copy()
    result.columns = pd.Index(new_names)
    return result
