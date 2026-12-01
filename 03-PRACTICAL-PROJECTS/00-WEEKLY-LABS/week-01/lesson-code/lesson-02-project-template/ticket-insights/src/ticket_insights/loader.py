"""Reading tickets from CSV files: the I/O boundary of the package.

Invalid rows are not silently dropped: they are returned with the reason,
so that the caller can log them, count them or stop.
"""

from __future__ import annotations

import csv
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import cast

from ticket_insights.models import Channel, Priority, Ticket

logger = logging.getLogger(__name__)

CHANNELS: frozenset[str] = frozenset({"email", "chat", "phone", "web_form"})
PRIORITIES: frozenset[str] = frozenset({"low", "medium", "high", "urgent"})


@dataclass(frozen=True, slots=True)
class RowError:
    line: int
    reason: str


@dataclass(frozen=True, slots=True)
class LoadResult:
    tickets: list[Ticket]
    errors: list[RowError]


def parse_row(row: dict[str, str]) -> Ticket:
    """Convert one CSV row to a Ticket. Raises ValueError with a clear message."""
    channel = row["channel"].strip().lower()
    if channel not in CHANNELS:
        raise ValueError(f"unknown channel {channel!r}")
    priority = row["priority"].strip().lower()
    if priority not in PRIORITIES:
        raise ValueError(f"unknown priority {priority!r}")
    raw_score = row["satisfaction"].strip()
    satisfaction = int(float(raw_score)) if raw_score else None
    if satisfaction is not None and not 1 <= satisfaction <= 5:
        raise ValueError(f"satisfaction out of range: {satisfaction}")
    return Ticket(
        ticket_id=row["ticket_id"].strip(),
        created_at=datetime.fromisoformat(row["created_at"].strip()),
        channel=cast(Channel, channel),
        category=row["category"].strip().lower(),
        priority=cast(Priority, priority),
        first_response_minutes=float(row["first_response_minutes"]),
        satisfaction=satisfaction,
    )


def load_tickets(path: Path) -> LoadResult:
    """Read a CSV export and return the valid tickets and the invalid rows."""
    tickets: list[Ticket] = []
    errors: list[RowError] = []
    with path.open(newline="", encoding="utf-8") as file:
        # Line 1 is the header, so data rows start at line 2.
        for line, row in enumerate(csv.DictReader(file), start=2):
            try:
                tickets.append(parse_row(row))
            except (KeyError, ValueError) as error:
                errors.append(RowError(line=line, reason=str(error)))
    logger.info("Loaded %d tickets from %s (%d invalid rows)", len(tickets), path, len(errors))
    return LoadResult(tickets=tickets, errors=errors)
