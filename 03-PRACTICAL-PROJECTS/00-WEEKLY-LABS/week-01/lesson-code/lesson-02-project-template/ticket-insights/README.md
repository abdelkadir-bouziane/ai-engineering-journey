# ticket-insights

Reference project of Lesson 1.2: a small, professionally structured Python package that computes support-ticket metrics from CSV exports.

```bash
uv sync                                        # create .venv from uv.lock
uv run ticket-insights report data/sample_tickets.csv --group-by channel
uv run pytest                                  # tests
uv run ruff check . && uv run ruff format --check .
uv run mypy src tests                          # strict type checking
```

Configuration (environment variables, see `.env.example`):

| Variable | Default | Meaning |
|---|---|---|
| `TICKET_INSIGHTS_LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING` or `ERROR` |
| `TICKET_INSIGHTS_SATISFACTION_THRESHOLD` | `4` | Minimum score counted as "satisfied" (1-5) |
