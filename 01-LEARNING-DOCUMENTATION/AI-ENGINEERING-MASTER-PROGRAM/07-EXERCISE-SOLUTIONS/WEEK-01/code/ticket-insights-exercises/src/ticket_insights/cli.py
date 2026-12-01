"""Command-line entry point: `ticket-insights report FILE [--group-by FIELD]`.

The CLI is a thin layer: it parses arguments, wires configuration, logging,
loading and metrics together, and formats the output.
"""

from __future__ import annotations

import argparse
import logging
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

from ticket_insights.config import load_settings
from ticket_insights.loader import load_tickets
from ticket_insights.logging_config import configure_logging
from ticket_insights.metrics import (
    group_by,
    median_first_response,
    p90_first_response,
    satisfaction_rate,
)
from ticket_insights.models import Ticket

logger = logging.getLogger(__name__)

GROUP_KEYS: dict[str, Callable[[Ticket], str]] = {
    "channel": lambda t: t.channel,
    "category": lambda t: t.category,
    "priority": lambda t: t.priority,
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ticket-insights", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    report = sub.add_parser("report", help="print metrics for a CSV export")
    report.add_argument("path", type=Path, help="CSV file with one ticket per row")
    report.add_argument("--group-by", choices=sorted(GROUP_KEYS), default="channel")
    report.add_argument(
        "--min-tickets",
        type=int,
        default=1,
        help="hide groups with fewer tickets than this (the ALL row is always shown)",
    )
    return parser


def format_row(name: str, tickets: list[Ticket], threshold: int) -> str:
    median = median_first_response(tickets)
    p90 = p90_first_response(tickets)
    rate = satisfaction_rate(tickets, threshold)
    median_text = f"{median:6.1f}" if median is not None else "     -"
    p90_text = f"{p90:6.1f}" if p90 is not None else "     -"
    rate_text = f"{rate:6.0%}" if rate is not None else "     -"
    return f"{name:<10} {len(tickets):>7} {median_text:>14} {p90_text:>8} {rate_text:>10}"


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        settings = load_settings()
    except ValueError as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        return 2
    configure_logging(settings.log_level)

    if not args.path.exists():
        print(f"File not found: {args.path}", file=sys.stderr)
        return 1
    result = load_tickets(args.path)
    for row_error in result.errors:
        logger.warning("Skipped line %d: %s", row_error.line, row_error.reason)

    groups = group_by(result.tickets, GROUP_KEYS[args.group_by])
    if args.min_tickets < 1:
        print("--min-tickets must be at least 1", file=sys.stderr)
        return 2
    print(
        f"{args.group_by:<10} {'tickets':>7} {'median 1st resp':>14} {'p90':>8} {'satisfied':>10}"
    )
    for name, tickets in groups.items():
        if len(tickets) >= args.min_tickets:
            print(format_row(name, tickets, settings.satisfaction_threshold))
    print(format_row("ALL", result.tickets, settings.satisfaction_threshold))
    return 0


if __name__ == "__main__":
    sys.exit(main())
