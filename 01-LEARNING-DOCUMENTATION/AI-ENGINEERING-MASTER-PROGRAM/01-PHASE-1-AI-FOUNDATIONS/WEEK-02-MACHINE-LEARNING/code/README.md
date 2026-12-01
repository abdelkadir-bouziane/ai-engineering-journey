# Week 2 Code

Reference code for the Week 2 lessons. Every `lesson_XX_*.py` file contains all the code blocks of one lesson, in order, and produces exactly the outputs shown in the lesson.

## Set Up

Copy this folder into your labs folder (so that the library stays untouched), then create the environment:

```bash
cp -r "<library>/01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" \
      "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-02/lesson-code"
cd "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-02/lesson-code"
uv sync                       # creates .venv from uv.lock (Python 3.12+; 3.13 recommended)
uv run python lesson_01_workflow.py
```

Run every script from this folder: they read `data/...` and write `models/...` and `figures/...` with relative paths. Lessons 2.1 and 2.2 download the California housing dataset the first time with `fetch_california_housing`; scikit-learn caches it in `~/scikit_learn_data` (about 370 KB), so an internet connection is needed only once.

Lesson 2.7 runs about 280 model fits and takes about 35 seconds on a 12-core laptop. Run one heavy script at a time: two scripts that both use all CPU cores (`n_jobs=-1` and the parallel gradient boosting of scikit-learn) can slow each other down dramatically.

## Contents

| Path | Used in | Content |
|---|---|---|
| `data/customers.csv` | Lessons 2.3-2.7, exercises, assessment | 5,000 fictional SaaS customers with a churn label (13.5% churn), reference date 1 July 2026 |
| `data/make_customers.py` | - | Generator of the churn data (deterministic, seed 7); read it after the week to see which patterns were planted |
| `churn_data.py` | Lessons 2.4-2.7, exercises | Shared helpers: `load_customers`, `prepare` (Lesson 2.3), `add_features` and `build_pipeline` (Lesson 2.6), the business assumptions and `profit` (Lessons 2.3 and 2.7), and the standard split |
| `lesson_01_workflow.py` ... `lesson_07_evaluation.py` | Lessons 2.1-2.7 | Runnable code of each lesson |
| `figures/kmeans_pca.png` | Lesson 2.5 | The PCA picture of the customer segments |
| `models/` | Lessons 2.1, 2.6, 2.7 | Created when you run the scripts (saved models; not committed) |

Functions that saved models depend on (`add_features`, `profit`) live in `churn_data.py`, not in the lesson scripts: `joblib` saves functions by reference, so a model that uses a function defined in a script could not be loaded by another program (Lesson 2.6, Step 7).

The scripts are generated from the lessons with `01-LEARNING-DOCUMENTATION/tools/run_lesson.py`, which also verifies that the outputs printed in the lessons are the real ones.

## Tested Versions

Python 3.13.18, scikit-learn 1.9.1, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, joblib 1.6.0, Matplotlib 3.11.2, uv 0.13.10 (2026-12-01). Random seeds are fixed everywhere, so you should get the same numbers with these versions. Other versions can change results in the last decimal, and occasionally more (for example, the choices of a random search); the lessons' verification notes give the versions that produced the outputs.
