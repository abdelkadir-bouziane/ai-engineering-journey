"""Dataset profiling with Pydantic models: profiles can be validated, saved as JSON and diffed."""

from __future__ import annotations

import pandas as pd
from pydantic import BaseModel, Field


class ColumnProfile(BaseModel):
    name: str
    dtype: str
    missing: int = Field(ge=0)
    missing_share: float = Field(ge=0, le=1)
    distinct: int = Field(ge=0)
    examples: list[str]
    minimum: float | None = None
    median: float | None = None
    maximum: float | None = None


class DatasetProfile(BaseModel):
    rows: int = Field(ge=0)
    duplicate_rows: int = Field(ge=0)
    columns: list[ColumnProfile]

    def to_markdown(self) -> str:
        """Render the profile as a Markdown table, for reports and pull requests."""
        lines = [
            f"**Rows:** {self.rows:,} · **Columns:** {len(self.columns)} · "
            f"**Exact duplicate rows:** {self.duplicate_rows:,}",
            "",
            "| Column | Type | Missing | Distinct | Min / Median / Max | Examples |",
            "|---|---|---|---|---|---|",
        ]
        for c in self.columns:
            stats = (
                f"{c.minimum:g} / {c.median:g} / {c.maximum:g}"
                if c.minimum is not None and c.median is not None and c.maximum is not None
                else "-"
            )
            examples = ", ".join(f"`{e[:30]}`" for e in c.examples)
            lines.append(
                f"| {c.name} | {c.dtype} | {c.missing:,} ({c.missing_share:.0%}) | "
                f"{c.distinct:,} | {stats} | {examples} |"
            )
        return "\n".join(lines) + "\n"


def profile_dataframe(df: pd.DataFrame, max_examples: int = 3) -> DatasetProfile:
    """Compute a profile: missing values, distinct values, examples and numeric statistics."""
    columns: list[ColumnProfile] = []
    for name in df.columns:
        series = df[name]
        non_missing = series.dropna()
        numeric = pd.api.types.is_numeric_dtype(series) and not pd.api.types.is_bool_dtype(series)
        columns.append(
            ColumnProfile(
                name=str(name),
                dtype=str(series.dtype),
                missing=int(series.isna().sum()),
                missing_share=round(float(series.isna().mean()), 4) if len(series) else 0.0,
                distinct=int(non_missing.nunique()),
                examples=[str(v) for v in non_missing.unique()[:max_examples]],
                minimum=float(non_missing.min()) if numeric and not non_missing.empty else None,
                median=float(non_missing.median()) if numeric and not non_missing.empty else None,
                maximum=float(non_missing.max()) if numeric and not non_missing.empty else None,
            )
        )
    return DatasetProfile(rows=len(df), duplicate_rows=int(df.duplicated().sum()), columns=columns)
