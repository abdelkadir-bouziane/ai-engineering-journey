# Project Status: Building the Learning System

This file records how far the **creation** of the learning system has progressed. (Your own study progress is tracked separately in `PROGRESS-TRACKER.md`.) It is updated at the end of every writing session, and it is the first file to read when work resumes.

**Last updated:** 2026-12-01 · **Last completed batch:** 2.2 (Week 2 + ebook Chapters 4-7)

---

## 1. Batch Plan

The work is divided into batches. Large batches are split into sub-batches of about one program week each, so that every session ends at a clean boundary with complete, reviewed files. Since batch 2.1, a **preview EPUB** (and, since batch 2.2, an **AZW3** copy for USB transfer) is rebuilt at the end of every sub-batch, so the learner can always read the theory of the next week.

| Batch | Content | Status |
|---|---|---|
| **1** | Requirements analysis, folder structure, manifests, global documents, master checklist, templates and style guide, 00-FOUNDATIONS, ebook toolchain, front matter, EPUB pipeline validated | **Done** |
| **2.1** | Week 1 (18 library files + code + data) + ebook Part I introduction and Chapters 1-3 + glossary (157 terms) + preview EPUB | **Done** |
| **2.2** | Week 2 (17 library files + code + data) + Chapters 4-7 + `09-REFERENCE-MATERIAL/math-refresher-exercises.md` + glossary (357 terms) + preview EPUB and AZW3; Lesson 1.5 speed claim fixed | **Done** |
| 2.3 | Week 3 + Chapters 8-9 | **Next** |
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

Progress: `curriculum.py status` reports **52 of 458** planned library files written (Weeks 1-2, 00-FOUNDATIONS, 10-TEMPLATES, glossary, math refresher). Ebook: front matter, Part I introduction and 7 of 40 chapters (about 39,000 words with the glossary).

The learner started Week 1 on 2026-12-01. Keep at least one week of content ahead of the learner.

## 2. What Batches 2.1 and 2.2 Produced

### Batch 2.1 (Week 1)

**Ebook source:** Part I introduction and Chapters 1-3 (14,400 words), `references/glossary.toml`, generated glossary, Kindle lint in `build_epub.py`, `build/make_glossary.py`. **Library:** Week 1 README, 8 lessons, exercises (22: 5 Core, 17 Stretch), mini-project *datakit*, assignment (Inside Airbnb market analysis), assessment, interview questions, `code/` (lesson scripts, `ticket-insights` reference project, synthetic support-ticket data). **Solutions:** `07-EXERCISE-SOLUTIONS/WEEK-01/` with 79 tests. **Tool:** `tools/run_lesson.py` (executes a lesson's `## Step` code blocks, writes the real outputs, generates the runnable script; without `--write` it verifies).

### Batch 2.2 (Week 2)

**Ebook source** (`01-LEARNING-DOCUMENTATION/KINDLE-EBOOK-SOURCE/chapters/part-1/`): `ch04-the-mathematics-behind-machine-learning.md` (4,472 words), `ch05-machine-learning-fundamentals.md` (3,808), `ch06-classical-machine-learning-algorithms.md` (3,997), `ch07-features-evaluation-and-model-selection.md` (3,818); glossary extended to 357 terms (`make_glossary.py` fixed: headings starting with "Part" were skipped).

**Week 2 library** (`01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/`): `README.md`, 7 lessons (California housing for 2.1-2.2; synthetic churn data for 2.3-2.7), `exercises.md` (15: 5 Core, 10 Stretch), `mini-project.md` (*bank-campaign*, real UCI Bank Marketing data), `assignment.md` (price model comparison on Inside Airbnb Bordeaux), `assessment.md` (Part C: fix a flawed, leaky script), `interview-questions.md` (13), and `code/` (7 lesson scripts, `churn_data.py`, `data/customers.csv` and its generator `data/make_customers.py` (seed 7, 5,000 customers, 13.5% churn, planted thresholds and interactions, a leaking column `retention_offer_sent`), `figures/kmeans_pca.png`, `pyproject.toml` with SciPy declared, `uv.lock`).

**Week 2 solutions** (`07-EXERCISE-SOLUTIONS/WEEK-02/`): `exercise-solutions.md`, `knowledge-check-answers.md` (35), `assessment-answers.md`, `mini-project-solution.md`, `assignment-reference.md`, `math-refresher-solutions.md`, and tested code: `code/exercises/` (21 tests), `code/bank-campaign/` (own uv project with lockfile, 7 tests, sample `REPORT.md`), `code/price-model/` (5 tests), `code/assessment/` (flawed and fixed scripts, 3 tests), `code/math-refresher/` (7 tests).

**Other:** `09-REFERENCE-MATERIAL/math-refresher-exercises.md` (12 exercises on Chapter 4); STUDY-PLAN Week 2 rebalanced to 21.5 h; ROADMAP, PROGRESS-TRACKER and `curriculum.toml` updated with the real mini-project and assignment names; Week 1 tracker hours corrected to 21.5; `02-KINDLE-EBOOK/` EPUB (406 KB) and AZW3 (566 KB).

**Lesson 1.5 fix (found by the learner):** Step 2 now compares several operations with a best-of-3 timer and a robust "at least 2x" check; the text gives measured factors (about 4x for a masked sum, about 100x for a dot product, about 11x when the loop runs over the NumPy array itself) and explains OpenBLAS thread oversubscription. Chapter 3, the assessment answer B3 and the learner's copy in `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/lesson-code/` were updated (the learner's copy was identical to the library version before the change).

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
| AZW3 converted from the EPUB with Calibre `ebook-convert` after every build | Kindle e-readers ignore EPUB files copied over USB, and the learner uses USB |
| **Glossary source in TOML** (`references/glossary.toml`), generated into the ebook and the library | One source, sorted automatically, coverage checked with `make_glossary.py --check` |
| **Kindle lint** in `build_epub.py`: code and diagram lines at most 60 characters, tables at most 4 columns, no escaped pipes in tables | Enforces readability automatically |
| **Lesson outputs are generated by executing the lesson** (`run_lesson.py`); no timing values in expected outputs | Outputs are always real; drift is detected; checks stay deterministic |
| Week 1 uses a **synthetic support-ticket dataset**; Week 2 a **synthetic churn dataset** with known planted patterns; each week's mini-project or assignment uses **real data** | Synthetic data lets lessons show what models recover; real data teaches real surprises |
| Week 2 mini-project on **UCI Bank Marketing** with a "reality check" milestone (timing-only model, within-month ranking, time split) | The dataset's well-known ROC AUC of about 0.8 mostly measures *when* a call was made; discovering it teaches honest evaluation |
| Week 2 assignment reuses the **Week 1 Inside Airbnb data** for a regression comparison | Continuity with Week 1; covers regression, which the mini-project does not |
| Functions that saved models depend on live in an importable module (`churn_data.py`) | joblib and pickle store functions by reference |
| Per week: about **2.5 h of Core exercises**, the rest Stretch; lesson times are coding-along estimates for an experienced developer | Keeps the standard week near 21 hours (checked day by day in STUDY-PLAN) |
| **Two ebook editions: English and Arabic** (no French edition, decided 2026-12-03). The Arabic edition is translated from the English chapters following `KINDLE-EBOOK-SOURCE/translations/TRANSLATION-GUIDE.md`: AI/ML/software jargon stays in English, explanations are in Arabic; built right to left | The learner reads the theory in Arabic while keeping the English vocabulary of the job |
| Exercise IDs `W.L.N`, knowledge checks `KC W.L.N`; solutions (including the math refresher's) always in `07-EXERCISE-SOLUTIONS` | Unique, traceable, and solutions stay separate from exercises |

## 4. Build and Test Toolchain (Writing Sessions)

These tools live in the session's temporary folder, which a reboot can wipe. Recreate them at the start of a session:

```bash
/usr/bin/python3 -m venv <tmp>/venv && <tmp>/venv/bin/pip install pypandoc-binary Pillow uv
# Java runtime: Eclipse Temurin JRE 21 (api.adoptium.net), extracted to <tmp>/dl-jre
# EPUBCheck 5.4.0: github.com/w3c/epubcheck/releases/download/v5.4.0/epubcheck-5.4.0.zip
#   (GitHub downloads are slow and flaky on this network: use a loop of `curl -C - --max-time 900`)
# Week environment for running lessons: copy the week's code/ folder and run `uv sync --python 3.13`
# AZW3: ebook-convert (Calibre 9.2.1, installed system-wide with apt)
```

- Use **`/usr/bin/python3`** to create venvs: the shell's `python3` belongs to an active pipenv environment of another project (`VIRTUAL_ENV` is set, and its `ensurepip` fails). Run `unset VIRTUAL_ENV` before `uv` commands.
- **Always set** `UV_PYTHON_INSTALL_DIR`, `UV_PYTHON_BIN_DIR`, `UV_CACHE_DIR` (and `UV_TOOL_*`) to the temporary folder when running uv, so nothing is written to the learner's `~/.local/bin`. `~/.local/bin/python3.13` belongs to the learner (uv-managed); do not touch it.
- **Run one CPU-heavy job at a time.** Two scripts using all 12 cores (`n_jobs=-1` plus scikit-learn's OpenMP gradient boosting) slowed each other down from 2 minutes to more than an hour.
- `fetch_california_housing` needs `SCIKIT_LEARN_DATA` pointed to a cache folder (or network access) in a fresh session.

**Validation results (2026-12-01, end of batch 2.2):** preview EPUB with front matter, Part I introduction, Chapters 1-7 and glossary: EPUBCheck 5.4.0 **0 fatals, 0 errors, 0 warnings, 0 infos**; Kindle lint 0 warnings; glossary check 357 entries, 0 missing terms; AZW3 conversion without warnings, Chapters 1-7 present. Library: 0 broken internal links; all 22 external links of Week 2 files and Chapters 4-7 reachable. All 7 Week 2 lessons re-executed with 0 differing outputs (with `-W error` for FutureWarning and DeprecationWarning); all Week 2 solution suites pass (43 tests) and Ruff is clean.

**Learner's machine:** Ubuntu 26.04, 12 cores, 14 GB RAM, Intel integrated graphics (no NVIDIA GPU), Docker 27.3, Node 22, Git 2.53, kubectl 1.29, uv 0.13.10, Python 3.13.18, Calibre 9.2.1. The journey folder is a Git repository with the learner's commits; do not commit unless asked. IPv6 connections to github.com fail on this network (probably the VPN); IPv4 works.

## 5. Facts Verified So Far (Reuse in Later Batches)

**Batch 1:** documentation URLs moved (OpenAI to `developers.openai.com/api/docs`, Anthropic to `platform.claude.com/docs`, Claude Agent SDK to `code.claude.com/docs`, Pydantic to `pydantic.dev/docs`, PyTorch to `docs.pytorch.org`, LlamaIndex to `developers.llamaindex.ai`); latest MCP specification **2026-07-28**; Ruff hook id `ruff-check`; Ingress NGINX retired.

**Batch 2.1 (tested with Python 3.13.18, uv 0.13.10, NumPy 2.5.5, pandas 3.1.2, pyarrow 26.0.1, Matplotlib 3.11.2, seaborn 0.13.2, Pydantic 2.14.4, pydantic-settings 2.16.3, pytest 9.2.0, Ruff 0.17.6, mypy 2.4.1, pandas-stubs):**

- `uv init` now creates a packaged project with src layout, `uv_build` backend and a console script; `--no-package` gives the flat `main.py` layout; `--lib` adds `py.typed`; uv environments contain no `pip` (`uv venv --seed` adds it); `uv export --no-emit-project` drops the `-e .` line. `uv init` creates a `.git` folder only outside an existing repository.
- pandas 3 (released 2026-01-21): `str` dtype for text; copy-on-write (subsets and extracted Series never modify the parent; chained assignment does nothing and emits `ChainedAssignmentError`); `to_numpy()` can return a read-only array; parsed dates are `datetime64[us]`; `groupby` on categoricals defaults to `observed=True`; `read_csv` treats `N/A` and `n/a` as missing by default; `select_dtypes(include="object")` still includes `str` columns with a deprecation warning.
- Pydantic 2.11+ settings `validate_by_name`, `validate_by_alias`, `serialize_by_alias` (older `populate_by_name` still works); Pydantic's datetime parser rejects `2026/01/05 10:12`.
- pandas `corr(method="spearman")` requires SciPy (lessons compute it as Pearson on ranks instead).
- seaborn 0.13.2 triggers a Matplotlib 3.11 `vert` deprecation warning internally; it is hidden by default filters.
- `run_lesson.py` must compile with `dont_inherit=True` (otherwise `from __future__ import annotations` leaks into lesson code and breaks Pydantic).
- Inside Airbnb: data under CC BY 4.0; URL pattern `data.insideairbnb.com/<country>/<region>/<city>/<date>/data/listings.csv.gz`; Bordeaux 2026-09-17 has 12,063 rows and 90 columns, 13 completely empty columns (including `host_since`, `host_response_rate`, `instant_bookable`), price missing 36% (structural: tied to zero availability), accents lost in neighbourhood names.
- **Speed of NumPy versus Python loops on this machine (corrected in batch 2.2):** about 4x for a masked sum over a Python list, about 100x for a dot product, about 11x when the Python loop iterates over the NumPy array itself. `np.dot` uses multithreaded OpenBLAS: on an idle machine the default threads win (0.15 ms against 0.62 ms single-threaded), but with all 12 cores busy they lose badly (8.97 ms against 0.92 ms). Pydantic validates 2,000 small rows in about 1 ms.

**Batch 2.2 (tested with scikit-learn 1.9.1, SciPy 1.18.1, joblib 1.6.0, plus the versions above):**

- scikit-learn: `root_mean_squared_error` replaces `mean_squared_error(squared=False)`; `LogisticRegression(penalty=...)` is deprecated since 1.8 (removal in 1.10): use `l1_ratio` (0 = L2, 1 = L1) and `C` (`C=np.inf` for no penalty); `TargetEncoder(shuffle=..., random_state=...)` deprecated in 1.9 (removal in 1.11): pass a splitter as `cv`; `HistGradientBoosting*` uses `categorical_features="from_dtype"` by default, at most 255 bins plus one for missing values, and early stopping keeps **all** trees (no rollback to the best iteration); `TunedThresholdClassifierCV(estimator, scoring=make_scorer(f), cv=..., store_cv_results=True)` works with custom profit scorers; `make_scorer(f, response_method="predict_proba", **kwargs)` passes the positive-class probability for binary problems; `RidgeCV`'s default leave-one-out criterion chose alpha 1000 on California housing where `cv=5` chose 316.2; `HistGradientBoostingClassifier` rejects sparse input (use `OneHotEncoder(sparse_output=False)`).
- joblib and pickle store functions by reference: any function inside a saved pipeline (a `FunctionTransformer`, a scorer) must live in an importable module, not in `__main__`.
- California housing: 20,640 districts; 992 at 5.0 or more (965 at exactly 5.00001), the capped target.
- **UCI Bank Marketing** (`bank-additional-full.csv`): download `https://archive.ics.uci.edu/static/public/222/bank+marketing.zip` (a zip containing `bank-additional.zip`); 41,188 rows, 12 exact duplicates, separator `;`, rows ordered by date from May 2008 to November 2010 (the year can be rebuilt from month decreases: 27,682 contacts in 2008 at 4.8% success, 11,436 in 2009 at 19.5%, 2,058 in 2010 at 52.1%); `duration` leaks (logistic ROC AUC 0.934 with it, 0.789 without); `"unknown"` in six columns (26% of rows), `pdays = 999` for 96.3%, `default = "yes"` for 3 clients. The UCI API has no license field: say "publicly available for research", cite Moro, Cortez and Rita (2014) and the DOI 10.24432/C5K306, do not redistribute. A model using only `month` and the economic indicators reaches a test ROC AUC of 0.807 (full model 0.813); within a month, ROC AUC is about 0.58; trained on the first 80% of rows, tuned boosting falls to 0.58 on the last 20% (99% of later euribor values lie outside the training range). The original paper (on 2008-2013 data) evaluated with a rolling window on the most recent contacts.
- **Inside Airbnb Bordeaux, price modeling:** 7,722 priced listings, 24 above 1,000 euros; `price_quote_price_per_night` equals `price` for every priced listing and `estimated_revenue_l365d` equals `price * estimated_occupancy_l365d` exactly (leaks); `price` comes from a quote for a specific stay, and the 458 listings with a minimum stay of 28 nights or more are priced from a discounted monthly rate (median 60 euros against 111).

## 6. Research Items for Later Batches

| Week | Item to verify |
|---|---|
| 3 | PyTorch CPU-only installation with uv (`--index https://download.pytorch.org/whl/cpu` or `[tool.uv.sources]`), Python 3.13 wheels, `torch.compile` status, MPS/CPU device selection; Fashion-MNIST download through torchvision; training time of small CNNs on this CPU (12 cores, no GPU) |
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

- **Resolved in batch 2.2:** the Lesson 1.5 speed claim (see section 2).
- **Volume:** about 460 library files and about 200,000-250,000 words of theory. Batch 2.2 (one week) produced about 60,000 words (16,100 of theory, 29,800 in the week's library files, 13,500 in solutions, 1,000 in the math refresher) and 67 files including code and data; each program week needs roughly one full working session.
- **Chapter length:** Chapters 2-7 are between 3,800 and 4,800 words, under the style guide's 5,000-word target. They cover every topic of their weeks; the consistency pass of batch 8 will check whether any section deserves more depth.
- **Week 2 time budget** is 21.5 hours with a 4-hour Day 6 (assignment and assessment on the same day); if the learner reports overload, move the assessment to the start of Week 3, Day 1.
- **Links to unwritten weeks** point to placeholder READMEs (marked *Status: planned*), so navigation works.
- **Paid APIs and GPUs:** code needing API keys or an NVIDIA GPU cannot be executed in the writing environment; such code will be checked against official documentation and tested with mocks, and lessons will say so. Week 3 (PyTorch) must run on CPU in reasonable time.
- **Full reference implementations** of the three major projects are not planned (guides give complete code for important components and specifications for the rest).
- **Glossary chapter numbers** point to the chapter that will explain a term in detail; for terms introduced early (for example "transformer"), that chapter may not be written yet.

## 8. How to Continue

1. Read this file and run `python3 01-LEARNING-DOCUMENTATION/tools/curriculum.py status`.
2. Recreate the toolchain (section 4).
3. Start **batch 2.3: Week 3 (Deep Learning with PyTorch) + ebook Chapters 8-9**, following the same process: research items first (section 6, Week 3), chapters, glossary update and check, dataset and code, lessons executed with `run_lesson.py`, exercises with tested solutions, mini-project and assignment with reference solutions, assessment, interview questions, week README, STUDY-PLAN check, link checks, **Arabic translation of the new chapters and glossary terms** (`translations/TRANSLATOR-BRIEF.md`, agents in waves of about 4), English and Arabic EPUBs with EPUBCheck, AZW3 files with `ebook-convert` (Arabic with `--extra-css assets/kindle-rtl-azw3.css`), copy to the Kindle if connected, status updates.

**Instruction to give:** *"Continue the AI Engineering Master Program: start batch 2.3 (Week 3 and ebook chapters 8-9)."*
