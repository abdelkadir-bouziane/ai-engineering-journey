# Lesson 1.2: Structuring a Professional Python Project

| | |
|---|---|
| **Week** | 1 - Advanced Python for AI |
| **Estimated time** | 75 minutes |
| **Prerequisites** | Lesson 1.1 |
| **Theory** | Ebook Chapter 2, sections 2.4 and 2.8 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch02-python-for-professional-ai-development.md#24-structuring-a-python-project)) |
| **Code** | [`../code/lesson-02-project-template/ticket-insights/`](../code/lesson-02-project-template/ticket-insights/README.md) (complete reference project) |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Organize a Python project into modules with clear responsibilities: domain types, I/O, pure logic, configuration and entry point.
2. Keep configuration out of the code and fail fast on invalid configuration.
3. Use logging correctly in an application and in library modules.
4. Write pytest tests with fixtures and parametrization, and measure coverage.
5. Enforce quality automatically with Ruff (lint and format) and mypy (strict type checking).

## Concept Recap

A professional project separates **what changes for different reasons**. Domain types describe the data. I/O code talks to files, networks and databases; it is the boundary where untrusted data enters. Pure functions contain the logic; they are easy to test because they have no side effects. Configuration comes from the environment, not from constants in the code. A thin entry point wires everything together. Chapter 2 explains the src layout, which forces tests to import the installed package, and the reasons why AI code in particular needs this discipline: notebook-style code mixes all these concerns, which makes it impossible to test and deploy.

| Term | Definition |
|---|---|
| **Entry point** | The function that starts the program (here, a command-line interface) |
| **Fixture** | A pytest function that provides test data or resources, injected by name |
| **Parametrization** | Running one test with several inputs |
| **Coverage** | The share of code lines executed by the tests |
| **Linter** | A tool that finds bugs and bad patterns without running the code |

## The Project You Will Build

`ticket-insights` reads a CSV export of support tickets and prints metrics per group:

```text
$ uv run ticket-insights report data/sample_tickets.csv --group-by channel
channel    tickets median 1st resp  satisfied
chat             5           72.9        33%
email            5           59.2        67%
phone            5           59.8        60%
web_form         5           27.6       100%
ALL             20           57.9        62%
```

It is deliberately small, so that the structure is visible. It uses only the standard library: later lessons add pandas and Pydantic. The complete, tested code is in the `code/lesson-02-project-template/ticket-insights/` folder. Type it yourself following the steps; consult the reference when stuck.

## Step 1: Create the Project and the Layout

```bash
cd "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01"
uv init --python 3.13 ticket-insights
cd ticket-insights
uv add --dev pytest pytest-cov ruff mypy
mkdir -p tests data
cp "<path-to-library>/WEEK-01-ADVANCED-PYTHON/code/lesson-02-project-template/ticket-insights/data/sample_tickets.csv" data/
```

The target structure:

```text
ticket-insights/
├── pyproject.toml
├── uv.lock
├── .env.example                  ← documents the configuration variables
├── data/sample_tickets.csv
├── src/ticket_insights/
│   ├── __init__.py
│   ├── models.py                 ← domain types (no I/O, no logic)
│   ├── loader.py                 ← I/O boundary: CSV rows -> Ticket objects
│   ├── metrics.py                ← pure functions: tickets -> numbers
│   ├── config.py                 ← settings from environment variables
│   ├── logging_config.py         ← logging setup, called once by the CLI
│   └── cli.py                    ← entry point: wires everything together
└── tests/
    ├── conftest.py               ← shared fixtures
    ├── test_metrics.py
    ├── test_loader.py
    └── test_cli_and_config.py
```

**How it works**

Each module has one reason to change. If the CSV format changes, only `loader.py` changes. If a new metric is needed, only `metrics.py` changes. The dependency direction is one-way: `cli` depends on everything; `metrics` and `loader` depend on `models`; `models` depends on nothing. This is a small-scale version of the layered architecture you will use in the major projects.

## Step 2: Domain Types

`src/ticket_insights/models.py`:

```python skip
"""Domain types. Plain, immutable data: no I/O and no business logic here."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

Channel = Literal["email", "chat", "phone", "web_form"]
Priority = Literal["low", "medium", "high", "urgent"]


@dataclass(frozen=True, slots=True)
class Ticket:
    ticket_id: str
    created_at: datetime
    channel: Channel
    category: str
    priority: Priority
    first_response_minutes: float
    satisfaction: int | None  # None when the customer did not answer the survey
```

**How it works**

- `Literal` types document the allowed values and let mypy catch typos such as `"Email"`.
- `frozen=True` makes instances immutable: a ticket cannot be modified by accident after loading, which removes a whole class of bugs in data pipelines.
- `slots=True` makes instances smaller and attribute access faster, which matters when you hold millions of objects.
- `int | None` makes "not rated" explicit. Using `0` for "missing" would silently lower every average.

## Step 3: The I/O Boundary

`src/ticket_insights/loader.py`:

```python skip
"""Reading tickets from CSV files: the I/O boundary of the package."""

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
```

**How it works**

- `parse_row` turns an untrusted dictionary of strings into a valid `Ticket`, or raises a `ValueError` that says exactly what is wrong. This is the "parse, don't validate" principle from Chapter 2: after this function, the rest of the code can trust every ticket.
- Invalid rows are **not silently dropped**. `load_tickets` returns them in `LoadResult.errors` with their line number. The caller decides what to do: log them, stop if there are too many, or write them to a quarantine file.
- `cast(Channel, channel)` tells the type checker what the runtime check already guarantees. Use `cast` only right after such a check.
- `logging.getLogger(__name__)` gives each module its own named logger (`ticket_insights.loader`). Library modules **create** loggers but never **configure** logging: that is the application's job.

## Step 4: Pure Logic

`src/ticket_insights/metrics.py`:

```python skip
"""Ticket metrics as pure functions: lists of tickets in, numbers out."""

from __future__ import annotations

import statistics
from collections import defaultdict
from collections.abc import Callable, Iterable

from ticket_insights.models import Ticket


def median_first_response(tickets: Iterable[Ticket]) -> float | None:
    """Median first-response time in minutes, or None if there are no tickets."""
    values = [t.first_response_minutes for t in tickets]
    return statistics.median(values) if values else None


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
```

**How it works**

- Each function takes data and returns a value. No files, no logging, no globals. You can test them with three hand-made tickets.
- The **median** is used for response times, not the mean, because response times are skewed: a few very slow tickets would pull the mean up (Chapter 3, section 3.10).
- `satisfaction_rate` ignores unrated tickets explicitly and returns `None` when nothing is rated, instead of dividing by zero or returning a misleading `0.0`.
- `group_by` takes a function as the key, so the same code groups by channel, category or priority.

## Step 5: Configuration from the Environment

`src/ticket_insights/config.py`:

```python skip
"""Configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR"]
_LEVELS: dict[str, LogLevel] = {
    "DEBUG": "DEBUG",
    "INFO": "INFO",
    "WARNING": "WARNING",
    "ERROR": "ERROR",
}
ENV_PREFIX = "TICKET_INSIGHTS_"


@dataclass(frozen=True, slots=True)
class Settings:
    log_level: LogLevel = "INFO"
    satisfaction_threshold: int = 4  # a score >= threshold counts as "satisfied"


def load_settings(environ: dict[str, str] | None = None) -> Settings:
    """Build Settings from environment variables, failing fast on invalid values."""
    env = os.environ if environ is None else environ
    raw_level = env.get(f"{ENV_PREFIX}LOG_LEVEL", "INFO").upper()
    level = _LEVELS.get(raw_level)
    if level is None:
        raise ValueError(f"{ENV_PREFIX}LOG_LEVEL must be one of {list(_LEVELS)}, got {raw_level!r}")
    raw_threshold = env.get(f"{ENV_PREFIX}SATISFACTION_THRESHOLD", "4")
    try:
        threshold = int(raw_threshold)
    except ValueError as error:
        raise ValueError(f"{ENV_PREFIX}SATISFACTION_THRESHOLD must be an integer") from error
    if not 1 <= threshold <= 5:
        raise ValueError(f"{ENV_PREFIX}SATISFACTION_THRESHOLD must be between 1 and 5")
    return Settings(log_level=level, satisfaction_threshold=threshold)
```

Document the variables in `.env.example` (committed), and keep real values in `.env` (never committed):

```bash
# .env.example
TICKET_INSIGHTS_LOG_LEVEL=INFO
TICKET_INSIGHTS_SATISFACTION_THRESHOLD=4
```

**How it works**

- A **prefix** (`TICKET_INSIGHTS_`) avoids collisions with other programs' variables.
- The function **fails fast**: an invalid value raises an error at startup, with a message that names the variable. A typo in production configuration should stop the program immediately, not cause strange behavior hours later.
- `load_settings` accepts an optional dictionary, so tests can pass a fake environment instead of modifying the real one.
- `raise ... from error` keeps the original exception attached (exception chaining), which preserves the full story in tracebacks.
- Lesson 1.4 replaces this hand-written loader with `pydantic-settings`, which does all of this declaratively. Writing it once by hand shows you what the library does for you.

## Step 6: Logging and the Entry Point

`src/ticket_insights/logging_config.py`:

```python skip
import logging


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-7s %(name)s: %(message)s",
        datefmt="%H:%M:%S",
    )
```

`src/ticket_insights/cli.py` (the important part):

```python skip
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
    return parser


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
    print(f"{args.group_by:<10} {'tickets':>7} {'median 1st resp':>14} {'satisfied':>10}")
    for name, tickets in groups.items():
        print(format_row(name, tickets, settings.satisfaction_threshold))
    print(format_row("ALL", result.tickets, settings.satisfaction_threshold))
    return 0
```

Register the command in `pyproject.toml`:

```toml
[project.scripts]
ticket-insights = "ticket_insights.cli:main"
```

Run it:

```bash
uv run ticket-insights report data/sample_tickets.csv --group-by priority
```

**Expected output**

```text
01:35:52 INFO    ticket_insights.loader: Loaded 20 tickets from data/sample_tickets.csv (0 invalid rows)
priority   tickets median 1st resp  satisfied
high             3           17.9       100%
low              7           59.8        33%
medium           9           72.9        50%
urgent           1           27.6       100%
ALL             20           57.9        62%
```

Try an invalid configuration, and add an invalid row to a copy of the CSV (a ticket with channel `fax`) to see the error handling:

```bash
TICKET_INSIGHTS_LOG_LEVEL=LOUD uv run ticket-insights report data/sample_tickets.csv
```

**Expected output**

```text
Configuration error: TICKET_INSIGHTS_LOG_LEVEL must be one of ['DEBUG', 'INFO', 'WARNING', 'ERROR'], got 'LOUD'
```

With the invalid row, the report still runs and the log says `WARNING ticket_insights.cli: Skipped line 22: unknown channel 'fax'`.

**How it works**

- `main` accepts `argv`, so tests can call `main(["report", ...])` directly, without starting a subprocess.
- `main` returns an **exit code** (0 for success, non-zero for errors) instead of calling `sys.exit` everywhere. Scripts and CI pipelines rely on exit codes.
- Logging is configured **once**, here, with the level from the settings. Log messages use `%s` placeholders instead of f-strings: the message is only formatted if the level is enabled, and log aggregation tools can group identical messages.
- Business output (the report) goes to standard output with `print`; diagnostics (logs, errors) go to standard error. This lets users redirect the report to a file without mixing in the logs.

## Step 7: Tests with Fixtures and Parametrization

`tests/conftest.py` defines shared fixtures:

```python skip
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
```

`tests/test_metrics.py`:

```python skip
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
```

`tests/test_loader.py` checks both the happy path and the error reporting:

```python skip
def test_load_tickets_keeps_valid_rows_and_reports_invalid_ones(csv_file: Path) -> None:
    result = load_tickets(csv_file)

    assert [t.ticket_id for t in result.tickets] == ["T-1", "T-2"]
    assert result.tickets[0].channel == "email"  # "Email" was normalized
    assert result.tickets[1].satisfaction is None  # empty score means "not rated"
    assert [(e.line, e.reason) for e in result.errors] == [
        (4, "unknown channel 'fax'"),
        (5, "satisfaction out of range: 9"),
    ]
```

Run the tests with coverage:

```bash
uv run pytest --cov=ticket_insights --cov-report=term-missing
```

**Expected output**

```text
Name                                    Stmts   Miss  Cover   Missing
---------------------------------------------------------------------
src/ticket_insights/__init__.py             1      0   100%
src/ticket_insights/cli.py                 48      4    92%   51-53, 72
src/ticket_insights/config.py              25      0   100%
src/ticket_insights/loader.py              42      1    98%   43
src/ticket_insights/logging_config.py       4      0   100%
src/ticket_insights/metrics.py             18      0   100%
src/ticket_insights/models.py              15      0   100%
---------------------------------------------------------------------
TOTAL                                     153      5    97%
13 passed in 0.04s
```

**How it works**

- A fixture is requested simply by naming it as a test parameter. `tmp_path` is a built-in fixture that gives each test its own temporary folder, so tests never touch real files.
- Parametrization runs one test function three times with different inputs, and reports each case separately.
- `pytest.approx` compares floating-point numbers with a tolerance; exact `==` on floats is fragile.
- The CSV fixture contains **invalid rows on purpose**: tests for error paths are as important as tests for the happy path.
- The coverage report lists the lines never executed (`Missing`). Here, lines 51-53 of `cli.py` handle a configuration error during `main`. Coverage does not prove correctness, but uncovered lines are untested by definition.

## Step 8: Automated Quality Gates

Add tool configuration to `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100
target-version = "py312"

[tool.ruff.lint]
# E/F: errors, I: import order, B: likely bugs, UP: modern syntax, SIM: simplifications
select = ["E", "F", "I", "B", "UP", "SIM"]

[tool.mypy]
strict = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-q"
```

Run the three gates:

```bash
uv run ruff format .        # format the code
uv run ruff check .         # lint
uv run mypy src tests       # strict type checking
```

When this reference project was first written, the tools found three real problems before any test ran:

```text
E501 Line too long (101 > 100)
  --> tests/test_cli_and_config.py:11:101
src/ticket_insights/config.py:38: error: Redundant cast to "Literal['DEBUG', 'INFO', 'WARNING', 'ERROR']"  [redundant-cast]
src/ticket_insights/cli.py:60: error: Assignment to variable "error" outside except: block  [misc]
```

The third one is a genuine trap: Python deletes the variable named in `except ValueError as error:` at the end of the `except` block, and the code later reused the name `error` for a loop variable. After the fixes, all three tools pass:

```text
All checks passed!
Success: no issues found in 11 source files
```

**How it works**

- `ruff format` makes formatting automatic and identical for everyone; nobody discusses style in code reviews.
- `ruff check` with the selected rule sets catches unused imports, unsorted imports, likely bugs (`B`) and outdated syntax (`UP`).
- `mypy --strict` requires every function to be fully typed and reports anything it cannot prove safe. Strict mode is demanding on old code, but on a new project it costs little and catches a lot.
- Week 17 runs exactly these commands in CI, and [04-git-workflow-for-learning.md](../../../00-FOUNDATIONS/04-git-workflow-for-learning.md) shows how to run Ruff automatically before each commit with pre-commit.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Logic inside the CLI or a notebook | Cannot test it without running the whole program | Move logic to pure functions; keep the entry point thin |
| Library modules calling `logging.basicConfig` | Duplicate or missing log lines, impossible to configure | Only the entry point configures logging |
| Catching `Exception` and continuing silently | Missing data with no trace | Catch specific exceptions; record or report every skipped item |
| Hard-coded paths and thresholds | Works only on your machine | Configuration from the environment, paths as arguments |
| Tests that read real project files | Tests break when data changes | Build test data in fixtures (`tmp_path`) |
| Running `python src/ticket_insights/cli.py` | `ModuleNotFoundError` for `ticket_insights` | Use the installed command (`uv run ticket-insights`) or `uv run python -m ticket_insights.cli` |

## Best Practices

- One module, one responsibility; dependencies point from the entry point inward.
- Validate and convert data at the boundary; trust typed objects inside.
- Return errors as data (`LoadResult.errors`) when the caller must decide what to do.
- Fail fast on invalid configuration, with messages that name the variable.
- Run format, lint, type check and tests before every commit, and in CI.
- Keep `main(argv)` callable from tests and return exit codes.

## Real-World Use Cases

- **Data ingestion jobs** in RAG systems (Week 7) follow this exact structure: loader (PDF, HTML), pure transformations (cleaning, chunking), configuration (chunk size, model name), entry point (CLI or scheduled job).
- **Evaluation runners** (Week 13) are command-line tools that load a dataset, compute metrics with pure functions and print a report, like `ticket-insights`.
- **Backend services** (FastAPI, from Week 5) use the same layering with an HTTP API as the entry point instead of a CLI.

## Knowledge Check

1. **KC 1.2.1** Why does `loader.py` return invalid rows instead of skipping them or raising on the first one?
2. **KC 1.2.2** Why should a library module never call `logging.basicConfig`?
3. **KC 1.2.3** What does the src layout protect you from in tests?
4. **KC 1.2.4** Why does `main` take an `argv` parameter and return an integer?
5. **KC 1.2.5** Give two reasons to use the median instead of the mean for response times.

Answers: [07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md)

## Further Reading

- [pytest: How to use fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html) - the official guide to fixtures and their scopes.
- [Ruff rules](https://docs.astral.sh/ruff/rules/) - what each rule set (`B`, `UP`, `SIM`, and others) checks.
- [Python Logging HOWTO](https://docs.python.org/3/howto/logging.html) - including the advice on logging in libraries.

> **Verification note:** the reference project was run on 2026-12-01 with Python 3.13.18, uv 0.13.10, pytest 9.2.0, Ruff 0.17.6 and mypy 2.4.1. All outputs above are real.
