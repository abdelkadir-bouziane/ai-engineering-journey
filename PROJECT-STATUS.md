# Project Status: Building the Learning System

This file records how far the **creation** of the learning system has progressed. (Your own study progress is tracked separately in `PROGRESS-TRACKER.md`.) It is updated at the end of every writing session, and it is the first file to read when work resumes.

**Last updated:** 2026-12-01 · **Last completed batch:** 2.1 (Week 1 + ebook Chapters 1-3)

---

## 1. Batch Plan

The work is divided into batches. Large batches are split into sub-batches of about one program week each, so that every session ends at a clean boundary with complete, reviewed files. Since batch 2.1, a **preview EPUB** is rebuilt at the end of every sub-batch, so the learner can always read the theory of the next week.

| Batch | Content | Status |
|---|---|---|
| **1** | Requirements analysis, folder structure, manifests, global documents, master checklist, templates and style guide, 00-FOUNDATIONS, ebook toolchain, front matter, EPUB pipeline validated | **Done** |
| **2.1** | Week 1 (18 library files + code + data) + ebook Part I introduction and Chapters 1-3 + glossary (157 terms) + preview EPUB | **Done** |
| 2.2 | Week 2 + Chapters 4-7 + `09-REFERENCE-MATERIAL/math-refresher-exercises.md` | **Next** |
| 2.3 | Week 3 + Chapters 8-9 | Planned |
| 2.4 | Week 4 + Chapters 10-12 + Phase 1 review | Planned |
| 3.1-3.4 | Weeks 5-8 + Chapters 13-20 + Part II introduction | Planned |
| 3.5 | Major Project 1 guide (12 files + 10 milestones) | Planned |
| 4.1-4.3 | Weeks 9-11 + Chapters 21-25 + Part III introduction | Planned |
| 4.4 | Week 12 + Major Project 2 guide + Chapter 26 | Planned |
| 5.1-5.4 | Weeks 13-16 + Chapters 27-31 + Part IV introduction | Planned |
| 6.1-6.4 | Weeks 17-20 + Chapters 32-37 + Part V introduction | Planned |
| 7.1-7.4 | Weeks 21-24 + Chapters 38-40 + Part VI introduction + Final Project guide | Planned |
| 7.5 | 08-INTERVIEW-PREPARATION + rest of 09-REFERENCE-MATERIAL + career templates | Planned |
| 8 | Ebook finalization: conclusion, references, consistency rewrite pass, final EPUB, EPUBCheck | Planned |
| 9 | Final quality review, ZIP package, QUALITY-REPORT.md | Planned |

Progress: `curriculum.py status` reports **34 of 458** planned library files written (Week 1, 00-FOUNDATIONS, 10-TEMPLATES, glossary). Ebook: front matter, Part I introduction and 3 of 40 chapters (about 19,400 words).

## 2. What Batch 2.1 Produced

**Ebook source** (`01-LEARNING-DOCUMENTATION/KINDLE-EBOOK-SOURCE/`): `chapters/part-1/00-part-intro.md`, `ch01-the-ai-engineering-landscape.md` (4,981 words), `ch02-python-for-professional-ai-development.md` (4,625 words), `ch03-numerical-computing-and-data-manipulation.md` (4,726 words), `references/glossary.toml` (157 terms), generated `chapters/99-back-matter/glossary.md`; build script extended with a Kindle lint; new `build/make_glossary.py`.

**Week 1 library** (`01-PHASE-1-AI-FOUNDATIONS/WEEK-01-ADVANCED-PYTHON/`): `README.md`, 8 lessons in `lessons/`, `exercises.md` (22 exercises: 5 Core, 17 Stretch), `mini-project.md` (datakit), `assignment.md` (Inside Airbnb market analysis), `assessment.md`, `interview-questions.md`, and `code/` (lesson scripts, `pyproject.toml` + `uv.lock`, the `ticket-insights` reference project, synthetic datasets and their generator, six figures).

**Week 1 solutions** (`07-EXERCISE-SOLUTIONS/WEEK-01/`): `exercise-solutions.md`, `knowledge-check-answers.md` (40 answers), `assessment-answers.md`, `mini-project-solution.md`, `assignment-reference.md`, and tested code: `code/datakit/` (25 tests), `code/exercises/` (28 tests), `code/ticket-insights-exercises/` (20 tests), `code/assessment/` (6 tests).

**Other:** `09-REFERENCE-MATERIAL/GLOSSARY.md` (generated), STUDY-PLAN Week 1 schedule rebalanced, MASTER-CHECKLIST updated, `02-KINDLE-EBOOK/AI-Engineering-Complete-Guide.epub` (preview edition, 350 KB).

**New tool:** `01-LEARNING-DOCUMENTATION/tools/run_lesson.py` executes the code blocks of a lesson (those in `## Step` sections), writes the real outputs into the "Expected output" blocks, and generates the runnable script in `code/`. Running it without `--write` verifies that the lesson's outputs are still exact.

## 3. Technical Decisions

| Decision | Reason |
|---|---|
| The workspace folder is the journey root | Avoids a redundant nesting level |
| **Theory is written once, as the ebook chapters**; lessons recap and link to them | No drifting duplicates; matches the Kindle-for-theory workflow |
| Week 12 has its own folder in addition to the project folder | Every week has a README |
| Weekly-labs folder `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS` | A place for lesson and exercise code |
| Major Project 2: **procurement operations agent**; final project default: **Customer Support Operations Platform** | Realistic, need every required technology |
| Python 3.13 via uv as the baseline (3.12+ supported) | Mature; the learner's system Python is 3.14 |
| EPUB built with pandoc; parts level 1, chapters level 2, split per chapter; TOC depth 3; front/back matter sub-headings demoted | Valid EPUB 3, page breaks per chapter, readable on Kindle |
| **Glossary source in TOML** (`references/glossary.toml`), generated into the ebook and the library | One source, sorted automatically, coverage checked with `make_glossary.py --check` |
| **Kindle lint** in `build_epub.py`: code and diagram lines at most 60 characters, tables at most 4 columns, no escaped pipes in tables | Enforces readability automatically |
| **Lesson outputs are generated by executing the lesson** (`run_lesson.py`) | Outputs are always real; drift is detected |
| Week 1 uses a **synthetic support-ticket dataset** (clean and corrupted versions, seed 42), and real **Inside Airbnb** data for the assignment | Clean version allows measuring cleaning quality; the support domain connects to the Week 4 mini-project and the final project; real data teaches real surprises |
| Per week: about **2.5 h of Core exercises**, the rest Stretch; lesson times are coding-along estimates for an experienced developer | Keeps the standard week near 21 hours (checked day by day in STUDY-PLAN) |
| Preview EPUB rebuilt after each week | The learner can start reading immediately |
| Exercise IDs `W.L.N`, knowledge checks `KC W.L.N` | Unique and traceable |

## 4. Build and Test Toolchain (Writing Sessions)

These tools live in a temporary session folder and must be recreated in a new session:

```bash
python3 -m venv <tmp>/venv && <tmp>/venv/bin/pip install pypandoc-binary Pillow uv
# Java runtime: Eclipse Temurin JRE 21 (api.adoptium.net), extracted to <tmp>/dl-jre
# EPUBCheck 5.4.0: github.com/w3c/epubcheck/releases/download/v5.4.0/epubcheck-5.4.0.zip
# Week environment for running lessons: copy the week's code/ folder and run `uv sync --python 3.13`
```

**Always set** `UV_PYTHON_INSTALL_DIR`, `UV_PYTHON_BIN_DIR`, `UV_CACHE_DIR` (and `UV_TOOL_*`) to the temporary folder when running uv in a writing session, so nothing is written to the learner's `~/.local/bin`.

**Validation results (2026-12-01):** preview EPUB with front matter, Part I introduction, Chapters 1-3 and glossary: EPUBCheck 5.4.0 **0 fatals, 0 errors, 0 warnings, 0 infos**; Kindle lint 0 warnings; glossary check 0 missing terms. Library: 0 broken internal links; all external links of Week 1 and chapters reachable. All Week 1 lessons re-executed with 0 differing outputs; all reference projects pass Ruff, mypy (strict where configured) and pytest.

**Learner's machine:** Ubuntu 26.04, 12 cores, 14 GB RAM, Intel integrated graphics (no NVIDIA GPU), Docker 27.3, Node 22, Git 2.53, kubectl 1.29; since 2026-12-01 also uv 0.13.10 and Python 3.13.18 (00-FOUNDATIONS done; Week 1 lab environment in `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/lesson-code`). The folder is now a Git repository (no commit yet). IPv6 connections to github.com fail on this network (probably the VPN); IPv4 works.

## 5. Facts Verified So Far (Reuse in Later Batches)

**Batch 1:** documentation URLs moved (OpenAI to `developers.openai.com/api/docs`, Anthropic to `platform.claude.com/docs`, Claude Agent SDK to `code.claude.com/docs`, Pydantic to `pydantic.dev/docs`, PyTorch to `docs.pytorch.org`, LlamaIndex to `developers.llamaindex.ai`); latest MCP specification **2026-07-28**; Ruff hook id `ruff-check`; Ingress NGINX retired.

**Batch 2.1 (tested with Python 3.13.18, uv 0.13.10, NumPy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, Matplotlib 3.11.2, seaborn 0.13.2, Pydantic 2.14.4, pydantic-settings 2.16.3, pytest 9.2.0, Ruff 0.17.6, mypy 2.4.1, pandas-stubs):**

- `uv init` now creates a packaged project with src layout, `uv_build` backend and a console script; `--no-package` gives the flat `main.py` layout; `--lib` adds `py.typed`; uv environments contain no `pip` (`uv venv --seed` adds it); `uv export --no-emit-project` drops the `-e .` line.
- pandas 3 (released 2026-01-21): `str` dtype for text; copy-on-write (subsets and extracted Series never modify the parent; chained assignment does nothing and emits `ChainedAssignmentError`); `to_numpy()` can return a read-only array; parsed dates are `datetime64[us]`; `groupby` on categoricals defaults to `observed=True`; `read_csv` treats `N/A` and `n/a` as missing by default.
- Pydantic 2.11+ settings `validate_by_name`, `validate_by_alias`, `serialize_by_alias` (older `populate_by_name` still works); Pydantic's datetime parser rejects `2026/01/05 10:12`.
- pandas `corr(method="spearman")` requires SciPy (lessons compute it as Pearson on ranks instead).
- seaborn 0.13.2 triggers a Matplotlib 3.11 `vert` deprecation warning internally; it is hidden by default filters.
- `run_lesson.py` must compile with `dont_inherit=True` (otherwise `from __future__ import annotations` leaks into lesson code and breaks Pydantic).
- Inside Airbnb: data under CC BY 4.0; URL pattern `data.insideairbnb.com/<country>/<region>/<city>/<date>/data/listings.csv.gz`; Bordeaux 2026-09-17 has 12,063 rows and 90 columns, 13 completely empty columns (including `host_since`, `host_response_rate`, `instant_bookable`), price missing 36% (structural: tied to zero availability), accents lost in neighbourhood names.
- On this machine, a Python loop is about 20-70 times slower than NumPy for simple reductions; Pydantic validates 2,000 small rows in about 1 ms.

## 6. Research Items for Later Batches

| Week | Item to verify |
|---|---|
| 2 | scikit-learn current version and API details (`set_output`, `HistGradientBoosting` categorical support, `root_mean_squared_error`); datasets available offline or via `fetch_openml` for the churn project |
| 3 | PyTorch CPU-only installation with uv (`--index https://download.pytorch.org/whl/cpu` or `[tool.uv.sources]`), Python 3.13 wheels, `torch.compile` status, MPS/CPU device selection; Fashion-MNIST download through torchvision |
| 4 | Hugging Face Transformers current major version and API changes; `Trainer` arguments; small models suitable for CPU fine-tuning; Ollama small models; tiktoken encodings |
| 5 | OpenAI API (Responses API versus Chat Completions), Anthropic Messages API, structured outputs and tool use on both, current model names and prices (load the `claude-api` reference skill for Anthropic) |
| 6 | pgvector current version (HNSW and IVFFlat parameters, iterative scans, filtering), Qdrant client API |
| 7 | LangChain v1 RAG approach (the old RAG tutorial URL redirects to a "deepagents" page), LlamaIndex current API, PDF extraction libraries (pypdf, PyMuPDF licensing, Docling) |
| 9-10 | LangGraph v1 API (`StateGraph`, checkpointers, `interrupt`, `Command`, retry policies), LangChain `create_agent` |
| 11 | MCP 2026-07-28 specification changes; Python SDK current API (FastMCP), transports, authorization |
| 13 | Ragas current API and metrics |
| 14 | Langfuse current SDK (OpenTelemetry-based), OpenTelemetry GenAI semantic conventions status |
| 15 | OWASP Top 10 for LLM Applications current edition |
| 18 | AWS free tier and credits for new accounts |
| 19 | Gateway API implementations suitable for kind |
| 20 | MLflow 3 API, vLLM supported GPUs (T4 on Colab), CPU options |

## 7. Unresolved Issues and Risks

- **To fix first in batch 2.2: Lesson 1.5, Step 2 speed claim is wrong and its check is fragile.** Found during the learner's setup (2026-12-01). On the learner's machine (the same machine the lesson was run on), the masked-sum example measures about **11x** (loop about 110 ms, vectorized about 10 ms, 5 runs), not "between 20x and 100x" as the *How it works* bullet says. The printed check `loop_seconds / vec_seconds > 10` therefore flips between `True` and `False` with background load (it printed `False` on the first run). Fix: lower the threshold (for example `> 3`) or change the example to a plain reduction, correct the bullet with the measured factor, re-check the overview sentence "typically 20 to 100 times faster" (line 24) against measurements, re-run `run_lesson.py --write`, and update the learner's copy in `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/lesson-code/`.

- **Volume:** about 460 library files and about 200,000-250,000 words of theory. Batch 2.1 (one week) produced about 55,000 words (40,000 in the library and solutions, 15,000 of theory) and 140 files including code, data and figures; at this quality level, each program week needs roughly one full working session.
- **Chapter length:** Chapters 2 and 3 are slightly under the style guide's 5,000-word target (4,625 and 4,726 words). They cover every Week 1 topic; the consistency pass of batch 8 will check whether any section deserves more depth.
- **Links to unwritten weeks** point to placeholder READMEs (marked *Status: planned*), so navigation works.
- **Paid APIs and GPUs:** code needing API keys or an NVIDIA GPU cannot be executed in the writing environment; such code will be checked against official documentation and tested with mocks, and lessons will say so.
- **Full reference implementations** of the three major projects are not planned (guides give complete code for important components and specifications for the rest).
- **Glossary chapter numbers** point to the chapter that will explain a term in detail; for terms introduced early (for example "transformer"), that chapter may not be written yet.

## 8. How to Continue

1. Read this file and run `python3 01-LEARNING-DOCUMENTATION/tools/curriculum.py status`.
2. Recreate the toolchain (section 4).
3. Start **batch 2.2: Week 2 (Machine Learning Fundamentals) + ebook Chapters 4-7 + math refresher exercises**, following the same process as batch 2.1: research items first, chapters, glossary update and check, dataset and code, lessons executed with `run_lesson.py`, exercises with tested solutions, mini-project and assignment with reference solutions, assessment, interview questions, week README, link checks, preview EPUB with EPUBCheck, status updates.

**Instruction to give:** *"Continue the AI Engineering Master Program: start batch 2.2 (Week 2 and ebook chapters 4-7)."*
