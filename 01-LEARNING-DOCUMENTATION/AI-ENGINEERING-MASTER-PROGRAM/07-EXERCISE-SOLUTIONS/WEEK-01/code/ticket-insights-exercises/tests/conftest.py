"""Shared pytest fixtures: small, explicit test data built in code."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pytest

from ticket_insights.models import Ticket

HEADER = "ticket_id,created_at,channel,category,priority,first_response_minutes,satisfaction\n"


def make_ticket(
    channel: str = "email", minutes: float = 10.0, satisfaction: int | None = 5
) -> Ticket:
    return Ticket(
        ticket_id="T-1",
        created_at=datetime(2026, 1, 5, 9, 0),
        channel=channel,  # type: ignore[arg-type]
        category="billing",
        priority="high",
        first_response_minutes=minutes,
        satisfaction=satisfaction,
    )


@pytest.fixture
def tickets() -> list[Ticket]:
    return [
        make_ticket("email", 10.0, 5),
        make_ticket("email", 30.0, 2),
        make_ticket("chat", 5.0, None),
    ]


@pytest.fixture
def csv_file(tmp_path: Path) -> Path:
    """A CSV export with two valid rows and two invalid rows."""
    path = tmp_path / "tickets.csv"
    path.write_text(
        HEADER
        + "T-1,2026-01-05 09:00:00,Email,billing,high,12.5,5.0\n"
        + "T-2,2026-01-05 10:00:00,chat,technical,low,3.0,\n"
        + "T-3,2026-01-05 11:00:00,fax,technical,low,3.0,4\n"
        + "T-4,2026-01-05 12:00:00,chat,technical,low,3.0,9\n",
        encoding="utf-8",
    )
    return path
