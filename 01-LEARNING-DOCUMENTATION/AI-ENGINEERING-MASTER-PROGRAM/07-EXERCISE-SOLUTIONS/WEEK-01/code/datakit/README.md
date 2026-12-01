# datakit (reference solution)

Reference solution of the Week 1 mini-project. Read [../../mini-project-solution.md](../../mini-project-solution.md) for the design explanation.

```bash
uv sync
uv run pytest --cov=datakit
uv run ruff check . && uv run mypy src tests
uv run datakit profile ../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-01-ADVANCED-PYTHON/code/data/support_tickets_raw.csv
```
