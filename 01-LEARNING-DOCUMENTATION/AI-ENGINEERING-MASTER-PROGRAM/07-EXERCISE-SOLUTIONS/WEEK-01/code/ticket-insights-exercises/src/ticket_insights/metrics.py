"""Ticket metrics as pure functions: lists of tickets in, numbers out.

No file access, no logging, no global state, so every function is trivial to test.
"""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Callable, Iterable

from ticket_insights.models import Ticket


def median_first_response(tickets: Iterable[Ticket]) -> float | None:
    """Median first-response time in minutes, or None if there are no tickets."""
    values = [t.first_response_minutes for t in tickets]
    return statistics.median(values) if values else None


def p90_first_response(tickets: Iterable[Ticket]) -> float | None:
    """90th percentile of first-response times (Exercise 1.2.2), or None if there are no tickets."""
    values = sorted(t.first_response_minutes for t in tickets)
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    return statistics.quantiles(values, n=10, method="inclusive")[-1]


def satisfaction_rate(tickets: Iterable[Ticket], threshold: int = 4) -> float | None:
    """Share of rated tickets with a score >= threshold, or None if nothing is rated."""
    scores = [t.satisfaction for t in tickets if t.satisfaction is not None]
    if not scores:
        return None
    return sum(score >= threshold for score in scores) / len(scores)


def group_by(tickets: Iterable[Ticket], key: Callable[[Ticket], str]) -> dict[str, list[Ticket]]:
    """Group tickets by the value returned by `key`, with groups sorted by name."""
    groups: defaultdict[str, list[Ticket]] = defaultdict(list)
    for ticket in tickets:
        groups[key(ticket)].append(ticket)
    return dict(sorted(groups.items()))
