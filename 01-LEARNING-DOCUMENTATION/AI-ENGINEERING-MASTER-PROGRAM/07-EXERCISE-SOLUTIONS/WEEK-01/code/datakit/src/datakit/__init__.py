"""datakit: typed, tested utilities to profile and clean tabular data."""

from datakit.columns import clean_column_names, to_snake_case
from datakit.missing import DEFAULT_PLACEHOLDERS, missing_report, standardize_missing
from datakit.outliers import flag_outliers, iqr_bounds
from datakit.parsing import (
    UnknownLabelError,
    normalize_labels,
    parse_bool,
    parse_datetime,
    parse_number,
)
from datakit.profile import ColumnProfile, DatasetProfile, profile_dataframe

__all__ = [
    "DEFAULT_PLACEHOLDERS",
    "ColumnProfile",
    "DatasetProfile",
    "UnknownLabelError",
    "clean_column_names",
    "flag_outliers",
    "iqr_bounds",
    "missing_report",
    "normalize_labels",
    "parse_bool",
    "parse_datetime",
    "parse_number",
    "profile_dataframe",
    "standardize_missing",
    "to_snake_case",
]
__version__ = "0.1.0"
