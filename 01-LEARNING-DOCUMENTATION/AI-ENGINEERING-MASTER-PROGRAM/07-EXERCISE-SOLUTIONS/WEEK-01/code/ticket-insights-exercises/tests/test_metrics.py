from __future__ import annotations

import pytest

from ticket_insights.metrics import (
    group_by,
    median_first_response,
    p90_first_response,
    satisfaction_rate,
)
from ticket_insights.models import Ticket


def test_median_first_response(tickets: list[Ticket]) -> None:
    assert median_first_response(tickets) == 10.0


def test_median_first_response_empty() -> None:
    assert median_first_response([]) is None


@pytest.mark.parametrize(
    ("threshold", "expected"),
    [(4, 0.5), (2, 1.0), (5, 0.5)],
)
def test_satisfaction_rate_ignores_unrated(
    tickets: list[Ticket], threshold: int, expected: float
) -> None:
    assert satisfaction_rate(tickets, threshold) == pytest.approx(expected)


def test_group_by_channel_sorted(tickets: list[Ticket]) -> None:
    groups = group_by(tickets, lambda t: t.channel)
    assert list(groups) == ["chat", "email"]
    assert len(groups["email"]) == 2


@pytest.mark.parametrize(
    ("minutes", "expected"),
    [([], None), ([7.0], 7.0), ([float(m) for m in range(1, 11)], 9.1)],
)
def test_p90_first_response(minutes: list[float], expected: float | None) -> None:
    from tests.conftest import make_ticket

    tickets = [make_ticket(minutes=m) for m in minutes]
    result = p90_first_response(tickets)
    assert result == (pytest.approx(expected) if expected is not None else None)
