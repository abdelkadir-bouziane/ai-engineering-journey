from __future__ import annotations

import pytest

from ticket_insights.metrics import group_by, median_first_response, satisfaction_rate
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
