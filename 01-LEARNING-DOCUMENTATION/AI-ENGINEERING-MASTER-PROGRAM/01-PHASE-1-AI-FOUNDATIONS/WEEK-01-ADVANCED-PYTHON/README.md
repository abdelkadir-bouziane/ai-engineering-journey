# Week 1: Advanced Python for AI

| | |
|---|---|
| **Phase** | 1 - AI, Machine Learning and Deep Learning Foundations |
| **Time** | 21.5 hours (18-24 hours) |
| **Ebook** | Chapters 1-3 |
| **Main deliverables** | *datakit* (a typed, tested data-cleaning package) and a market-analysis app on real Inside Airbnb data |

## Why This Week Matters

Every AI system is a software system that moves data between files, databases, APIs and models. Before you can train a model, build a RAG pipeline or deploy an agent, you need a reliable working environment and fluency with the tools that turn raw data into clean arrays and tables. Weak foundations here show up later as irreproducible results, silent data bugs and code that cannot be tested or deployed.

You already write Python professionally, so this week does not teach the language. It teaches what is specific to professional AI work: reproducible environments with uv and lockfiles, a project structure that keeps logic testable, the language features that every AI codebase uses (protocols, generators, decorators, asyncio), data validation with Pydantic (the same library that later validates LLM outputs), vectorized computing with NumPy, data manipulation and cleaning with pandas 3, and honest visualization.

The week also sets the tone for the whole program: every claim is measured, every cleaning decision is documented, and every piece of code has tests.

## Learning Objectives

By the end of the week, you will be able to:

1. Create and reproduce Python environments with uv, `pyproject.toml` and a lockfile, and work with the classic `venv` + `pip` workflow.
2. Structure a Python package with a src layout, configuration from the environment, logging, tests, Ruff and mypy.
3. Use protocols, dataclasses, generators, context managers, decorators and asyncio in AI-style code.
4. Validate, normalize and serialize data with Pydantic, generate JSON Schema, and load settings with pydantic-settings.
5. Write vectorized NumPy code, use broadcasting deliberately, and implement a linear layer and a cosine-similarity search.
6. Manipulate tabular data with pandas 3: selection, grouping, joins, reshaping and time series.
7. Profile and clean a messy dataset with explicit, documented and validated decisions.
8. Explore data visually with Matplotlib and seaborn, and use notebooks without hidden-state problems.

## Prerequisites

- [00-FOUNDATIONS](../../00-FOUNDATIONS/README.md) completed: uv installed, Python 3.13 available, VS Code configured.
- Professional experience with Python (functions, classes, exceptions, modules).
- No machine learning knowledge is needed yet.

## Theory: Read First

| Chapter | Sections | Reading time | Source |
|---|---|---|---|
| Chapter 1: The AI Engineering Landscape | All | 45 min | [Markdown](../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch01-the-ai-engineering-landscape.md) |
| Chapter 2: Python for Professional AI Development | All | 1 h | [Markdown](../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch02-python-for-professional-ai-development.md) |
| Chapter 3: Numerical Computing and Data Manipulation | All | 1 h | [Markdown](../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch03-numerical-computing-and-data-manipulation.md) |

Also read the introduction of Part I in the ebook (5 minutes). Allow some extra time for the key takeaways and your notes: 3.5 hours of theory in total.

## Lessons

| # | Lesson | Time | You will build |
|---|---|---|---|
| 1.1 | [Professional Python Environments and Dependency Management](lessons/01-professional-python-environments.md) | 45 min | A uv project, locked and reproducible |
| 1.2 | [Structuring a Professional Python Project](lessons/02-python-project-structure-and-tooling.md) | 75 min | `ticket-insights`: src layout, config, logging, CLI, tests, Ruff, mypy |
| 1.3 | [Advanced Python Features for AI Code](lessons/03-advanced-python-for-ai.md) | 75 min | Protocols, generators, a retry decorator, concurrent async calls |
| 1.4 | [Pydantic Fundamentals](lessons/04-pydantic-fundamentals.md) | 60 min | Validated models, JSON Schema for LLM output, settings, a data-quality gate |
| 1.5 | [NumPy for AI](lessons/05-numpy-for-ai.md) | 60 min | Vectorized code, broadcasting, a linear layer, cosine-similarity search |
| 1.6 | [Data Manipulation with Pandas](lessons/06-pandas-data-manipulation.md) | 60 min | Grouping, safe joins, reshaping, time series, Parquet |
| 1.7 | [Data Cleaning and Preprocessing](lessons/07-data-cleaning-and-preprocessing.md) | 60 min | A validated cleaning pipeline with a cleaning report |
| 1.8 | [Data Visualization and Jupyter Notebooks](lessons/08-visualization-and-notebooks.md) | 45 min | Six honest charts and a reproducible notebook setup |

All lesson code runs as shown: the outputs in the lessons are real. Runnable scripts and the data are in [code/](code/README.md).

## Practical Work

| Item | Level | Time | Link |
|---|---|---|---|
| Exercises 1.1.1, 1.2.2, 1.3.2, 1.4.1, 1.5.1 | Core | 2.5 h | [exercises.md](exercises.md) |
| 17 other exercises | Stretch | optional | [exercises.md](exercises.md) |
| Mini-project: *datakit* | Core | 2 h | [mini-project.md](mini-project.md) |
| Assignment: short-term rental market analysis app (Inside Airbnb) | Core | 2.5 h | [assignment.md](assignment.md) |
| Weekly assessment | Core | 1.5 h | [assessment.md](assessment.md) |
| Interview questions | Practice | 20 min | [interview-questions.md](interview-questions.md) |

Solutions: [07-EXERCISE-SOLUTIONS/WEEK-01](../../07-EXERCISE-SOLUTIONS/WEEK-01/) (exercise solutions, knowledge-check answers, assessment answers, mini-project and assignment reference notes, and tested code).

## How to Study This Week

The day-by-day plan is in [STUDY-PLAN.md](../../STUDY-PLAN.md#week-1-advanced-python-for-ai). In short:

1. **Day 1:** set up your machine (00-FOUNDATIONS), read Chapter 1 and the first half of Chapter 2, do Lesson 1.1.
2. **Days 2-4:** read the rest of Chapters 2 and 3 on your Kindle, one block each morning; then do the lessons in order and the Core exercises.
3. **Day 5:** build *datakit*, then start the assignment (download, profile, clean).
4. **Day 6:** finish the assignment, take the assessment in one sitting, update the progress tracker.

Copy the [code](code/README.md) folder into `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/` and type the lesson code yourself; use the provided scripts to compare when something does not work.

> **Note on versions:** the lessons were run with pandas 3.1, NumPy 2.5, Pydantic 2.14 and uv 0.13 (December 2026). pandas 3 changed behaviors that most online tutorials still show the old way (copy-on-write, the `str` dtype, chained assignment); the lessons point out each difference.

## Skills Checklist

Identical to the list in [PROGRESS-TRACKER.md](../../PROGRESS-TRACKER.md#week-1-advanced-python-for-ai). Tick a skill only when you can do it without help.

- [ ] Create a reproducible Python project with uv, `pyproject.toml` and a lockfile
- [ ] Structure a package (src layout) with tests, Ruff linting and type checking
- [ ] Use type hints, dataclasses, generators, context managers and decorators fluently
- [ ] Define and validate data with Pydantic models and settings
- [ ] Replace Python loops with vectorized NumPy operations and broadcasting
- [ ] Load, clean, transform, aggregate and join data with pandas
- [ ] Explore a dataset visually and present findings clearly

## Resources

| Resource | Why |
|---|---|
| [uv: Working on projects](https://docs.astral.sh/uv/guides/projects/) | The official guide to the workflow of Lesson 1.1 |
| [Python for Data Analysis, 3rd edition](https://wesmckinney.com/book/) | Free online book by the creator of pandas; the reference for Lessons 1.6-1.7 |
| [NumPy: Broadcasting](https://numpy.org/doc/stable/user/basics.broadcasting.html) | The rules with diagrams, for Lesson 1.5 |
| [Pydantic: Models](https://pydantic.dev/docs/validation/latest/concepts/models/) | The core concepts of Lesson 1.4 |

## Before Moving On

You are ready for Week 2 when you can, without looking at the lessons:

- create a uv project, add dependencies and rebuild its environment from the lockfile;
- explain why the src layout, pure functions and configuration from the environment make code testable;
- write a Pydantic model with field constraints and a cross-field rule, and validate JSON against it;
- predict the shape of a broadcast NumPy operation and spot the `(n,)` versus `(n, 1)` bug;
- group, join (safely) and reshape a pandas DataFrame, and explain what changed in pandas 3;
- clean a messy column and justify each decision (placeholders, impossible values, outliers, missing values);
- choose the right chart for a question and write a title that states the finding.

If one of these is shaky, spend an extra hour on the corresponding lesson and its exercises before starting Week 2.
