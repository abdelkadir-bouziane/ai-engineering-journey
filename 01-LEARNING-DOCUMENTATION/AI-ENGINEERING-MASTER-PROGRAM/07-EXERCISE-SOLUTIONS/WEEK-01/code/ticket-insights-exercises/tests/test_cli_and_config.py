from __future__ import annotations

from pathlib import Path

import pytest

from ticket_insights.cli import main
from ticket_insights.config import load_settings


def test_report_prints_one_row_per_group(
    csv_file: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(["report", str(csv_file), "--group-by", "channel"])

    output = capsys.readouterr().out.splitlines()
    assert exit_code == 0
    assert output[0].startswith("channel")
    assert [line.split()[0] for line in output[1:]] == ["chat", "email", "ALL"]


def test_missing_file_returns_error_code(tmp_path: Path) -> None:
    assert main(["report", str(tmp_path / "nope.csv")]) == 1


def test_settings_defaults() -> None:
    settings = load_settings({})
    assert settings.log_level == "INFO"
    assert settings.satisfaction_threshold == 4


@pytest.mark.parametrize(
    "environ",
    [
        {"TICKET_INSIGHTS_LOG_LEVEL": "LOUD"},
        {"TICKET_INSIGHTS_SATISFACTION_THRESHOLD": "nine"},
        {"TICKET_INSIGHTS_SATISFACTION_THRESHOLD": "9"},
    ],
)
def test_invalid_settings_fail_fast(environ: dict[str, str]) -> None:
    with pytest.raises(ValueError):
        load_settings(environ)


@pytest.mark.parametrize(
    ("min_tickets", "expected_groups"),
    [(1, ["chat", "email", "ALL"]), (2, ["ALL"]), (5, ["ALL"])],
)
def test_min_tickets_hides_small_groups(
    csv_file: Path, capsys: pytest.CaptureFixture[str], min_tickets: int, expected_groups: list[str]
) -> None:
    assert main(["report", str(csv_file), "--min-tickets", str(min_tickets)]) == 0
    lines = capsys.readouterr().out.splitlines()[1:]
    assert [line.split()[0] for line in lines] == expected_groups


def test_min_tickets_must_be_positive(csv_file: Path) -> None:
    assert main(["report", str(csv_file), "--min-tickets", "0"]) == 2
