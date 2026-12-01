# Week 1 Code

Reference code for the Week 1 lessons. Every `lesson_XX_*.py` file contains all the code blocks of one lesson, in order, and produces exactly the outputs shown in the lesson.

## Set Up

Copy this folder into your labs folder (so that the library stays untouched), then create the environment:

```bash
cp -r "<library>/01-PHASE-1-AI-FOUNDATIONS/WEEK-01-ADVANCED-PYTHON/code" \
      "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/lesson-code"
cd "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/lesson-code"
uv sync                       # creates .venv from uv.lock (Python 3.12+; 3.13 recommended)
uv run python lesson_05_numpy.py
```

Run every script from this folder: they read `data/...` with relative paths.

## Contents

| Path | Used in | Content |
|---|---|---|
| `data/support_tickets.csv` | Lessons 1.3-1.6, 1.8 | 2,000 fictional support tickets, clean ("ground truth") |
| `data/support_tickets_raw.csv` | Lessons 1.4, 1.7, exercises | The same tickets with realistic quality problems (2,025 rows) |
| `data/agents.csv` | Lesson 1.6 | Lookup table of 12 support agents |
| `data/make_support_tickets.py` | - | Generator of the three files (deterministic, seed 42) |
| `lesson-02-project-template/ticket-insights/` | Lesson 1.2 | Complete reference project: src layout, tests, Ruff, mypy |
| `lesson_03_advanced_python.py` ... `lesson_08_visualization.py` | Lessons 1.3-1.8 | Runnable code of each lesson |
| `figures/` | Lesson 1.8 | The charts produced by `lesson_08_visualization.py` |

The scripts are generated from the lessons with `01-LEARNING-DOCUMENTATION/tools/run_lesson.py`, which also verifies that the outputs printed in the lessons are the real ones.

## Tested Versions

Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, Matplotlib 3.11.2, seaborn 0.13.2, Pydantic 2.14.4, pydantic-settings 2.16.3, pytest 9.2.0, Ruff 0.17.6, mypy 2.4.1, uv 0.13.10 (2026-12-01). Newer patch versions should give the same results; if a newer major version changes behavior, the lesson's verification note tells you which version produced the outputs.
