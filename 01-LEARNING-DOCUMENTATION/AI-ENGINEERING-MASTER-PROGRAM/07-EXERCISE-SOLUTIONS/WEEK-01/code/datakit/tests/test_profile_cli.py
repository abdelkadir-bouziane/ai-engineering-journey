from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from datakit import profile_dataframe
from datakit.cli import main


@pytest.fixture
def messy_csv(tmp_path: Path) -> Path:
    path = tmp_path / "messy.csv"
    pd.DataFrame(
        {
            "Ticket ID": ["T-1", "T-2", "T-2", "T-3"],
            "Score (1-5)": ["4", "N/A", "N/A", "5"],
            "Minutes": [10.0, 20.0, 20.0, None],
        }
    ).to_csv(path, index=False)
    return path


def test_profile_dataframe(messy_csv: Path) -> None:
    profile = profile_dataframe(pd.read_csv(messy_csv))
    assert profile.rows == 4
    assert profile.duplicate_rows == 1
    minutes = next(c for c in profile.columns if c.name == "Minutes")
    assert (minutes.missing, minutes.median) == (1, 20.0)
    assert "| Minutes |" in profile.to_markdown()


def test_cli_profile_json(messy_csv: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["profile", str(messy_csv), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["rows"] == 4


def test_cli_clean_writes_parquet(messy_csv: Path, tmp_path: Path) -> None:
    out = tmp_path / "clean.parquet"
    assert main(["clean", str(messy_csv), "--out", str(out)]) == 0
    cleaned = pd.read_parquet(out)
    assert cleaned.columns.tolist() == ["ticket_id", "score_1_5", "minutes"]
    assert len(cleaned) == 3
    assert cleaned["score_1_5"].isna().sum() == 1


def test_cli_rejects_unknown_file_type(tmp_path: Path) -> None:
    bad = tmp_path / "data.xlsx"
    bad.write_text("x")
    assert main(["profile", str(bad)]) == 1
