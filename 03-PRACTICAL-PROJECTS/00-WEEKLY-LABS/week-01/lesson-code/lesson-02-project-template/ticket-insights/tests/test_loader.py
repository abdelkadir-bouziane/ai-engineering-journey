from __future__ import annotations

from pathlib import Path

from ticket_insights.loader import load_tickets


def test_load_tickets_keeps_valid_rows_and_reports_invalid_ones(csv_file: Path) -> None:
    result = load_tickets(csv_file)

    assert [t.ticket_id for t in result.tickets] == ["T-1", "T-2"]
    assert result.tickets[0].channel == "email"  # "Email" was normalized
    assert result.tickets[1].satisfaction is None  # empty score means "not rated"
    assert [(e.line, e.reason) for e in result.errors] == [
        (4, "unknown channel 'fax'"),
        (5, "satisfaction out of range: 9"),
    ]
