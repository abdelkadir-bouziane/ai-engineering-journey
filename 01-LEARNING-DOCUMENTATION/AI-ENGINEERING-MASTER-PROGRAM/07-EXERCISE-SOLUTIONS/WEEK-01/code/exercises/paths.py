"""Location of the Week 1 data, relative to this solutions folder."""

from pathlib import Path

WEEK_CODE = (
    Path(__file__).resolve().parents[4]
    / "01-PHASE-1-AI-FOUNDATIONS"
    / "WEEK-01-ADVANCED-PYTHON"
    / "code"
)
DATA_DIR = WEEK_CODE / "data"
