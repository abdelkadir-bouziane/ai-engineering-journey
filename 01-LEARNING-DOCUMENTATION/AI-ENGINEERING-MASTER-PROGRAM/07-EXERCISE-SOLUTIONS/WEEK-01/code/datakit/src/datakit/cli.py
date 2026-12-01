"""Command-line interface.

datakit profile FILE [--json]          print a profile (Markdown table or JSON)
datakit clean FILE --out OUT           snake_case columns, placeholders to missing,
                                       exact duplicates removed; writes CSV or Parquet
"""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from datakit.columns import clean_column_names
from datakit.missing import standardize_missing
from datakit.profile import profile_dataframe

logger = logging.getLogger("datakit")


def read_table(path: Path) -> pd.DataFrame:
    """Read CSV (also .csv.gz) or Parquet, based on the file name."""
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    if path.name.endswith((".csv", ".csv.gz")):
        return pd.read_csv(path, low_memory=False)
    raise ValueError(f"unsupported file type: {path.name} (use .csv, .csv.gz or .parquet)")


def write_table(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".parquet":
        df.to_parquet(path, index=False)
    elif path.suffix == ".csv":
        df.to_csv(path, index=False)
    else:
        raise ValueError(f"unsupported output type: {path.name} (use .csv or .parquet)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="datakit", description="Profile and clean tabular data.")
    sub = parser.add_subparsers(dest="command", required=True)
    profile = sub.add_parser("profile", help="print a data profile")
    profile.add_argument("path", type=Path)
    profile.add_argument("--json", action="store_true", help="output JSON instead of Markdown")
    clean = sub.add_parser("clean", help="apply generic cleaning steps")
    clean.add_argument("path", type=Path)
    clean.add_argument("--out", type=Path, required=True)
    return parser


def run_clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    cleaned = clean_column_names(df)
    missing_before = int(cleaned.isna().sum().sum())
    cleaned = standardize_missing(cleaned)
    placeholders = int(cleaned.isna().sum().sum()) - missing_before
    deduplicated = cleaned.drop_duplicates()
    report = {
        "rows_in": len(df),
        "placeholders_to_missing": placeholders,
        "duplicates_removed": len(cleaned) - len(deduplicated),
        "rows_out": len(deduplicated),
    }
    return deduplicated, report


def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    args = build_parser().parse_args(argv)
    try:
        df = read_table(args.path)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    if args.command == "profile":
        profile = profile_dataframe(df)
        print(profile.model_dump_json(indent=2) if args.json else profile.to_markdown())
        return 0

    cleaned, report = run_clean(df)
    try:
        write_table(cleaned, args.out)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    for key, value in report.items():
        logger.info("%-24s %s", key, value)
    logger.info("written %s", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
