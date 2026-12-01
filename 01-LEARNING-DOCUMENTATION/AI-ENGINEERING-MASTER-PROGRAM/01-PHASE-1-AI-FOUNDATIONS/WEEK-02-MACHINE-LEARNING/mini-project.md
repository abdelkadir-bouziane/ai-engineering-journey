# Mini-Project: bank-campaign, Predicting Who Will Subscribe

| | |
|---|---|
| **Week** | 2 - Machine Learning Fundamentals |
| **Time** | 2.5 hours (core), plus 1-2 hours of stretch goals |
| **Skills** | Data audit, leakage detection, scikit-learn pipelines, cross-validation, tuning, business metrics, honest evaluation |
| **Reference solution** | [07-EXERCISE-SOLUTIONS/WEEK-02/mini-project-solution.md](../../07-EXERCISE-SOLUTIONS/WEEK-02/mini-project-solution.md) (open it only after building your own version) |

## 1. Overview

The lessons of this week used a fictional churn dataset designed to teach. In this mini-project, you apply the same workflow end to end on **real data** collected by a bank: 41,188 phone calls of marketing campaigns that offered clients a term deposit. You will audit the data, find the column that leaks the answer, build and compare pipelines, tune a model, express its value in business terms, and then put your own result to a **reality check**. The last step is the most important one: real data hides surprises that a single test score does not reveal.

## 2. Business Problem

A Portuguese bank sells term deposits by phone. Calls are expensive (an agent's time) and annoying for clients who are not interested. The marketing team wants a model that scores clients **before** a call, so that agents call the most promising clients first. The team can call about **10% of the clients** of a list in each campaign. They ask two questions:

1. If we call the 10% best-scored clients, how many of them will subscribe, compared with calling at random?
2. Can we trust this number for our next campaigns?

## 3. Objectives

1. Audit a real dataset: duplicates, placeholder values, sentinel values, the target rate and how it changes over time.
2. Detect target leakage from the documentation and confirm it with an experiment.
3. Build leak-free pipelines and compare a baseline, logistic regression and gradient boosting with cross-validation.
4. Tune a model and decide, with a paired comparison, whether tuning was worth it.
5. Report the model's value with precision at 10% and lift, using the test set once.
6. Question what the score really measures, and evaluate the model as it would be used: on future campaigns.

## 4. The Data

**Bank Marketing (with social/economic context)**, from the UCI Machine Learning Repository, file `bank-additional-full.csv`: 41,188 rows, 20 input columns and the target `y` ("has the client subscribed a term deposit?"). The dataset is described in Moro, S., Cortez, P. and Rita, P. (2014), *A data-driven approach to predict the success of bank telemarketing*, Decision Support Systems, 62, 22-31. The authors state that it is publicly available for research and ask users to cite this paper; the UCI DOI is [10.24432/C5K306](https://doi.org/10.24432/C5K306). Do not redistribute the file; download it from UCI.

Read the file `bank-additional-names.txt` included in the archive before writing any code. Three facts in it matter for this project:

- The rows are **ordered by date**, from May 2008 to November 2010, but only the month and day of the week are recorded, not the year.
- Missing values of categorical columns are coded as the text `"unknown"`, and `pdays = 999` means "the client was never contacted before".
- One column must be discarded "if the intention is to have a realistic predictive model". Find it and understand why (M2).

The columns fall into four groups: client data (`age`, `job`, `marital`, `education`, `default`, `housing`, `loan`), the current campaign (`contact`, `month`, `day_of_week`, `duration`, `campaign`), previous campaigns (`pdays`, `previous`, `poutcome`) and five indicators of the economic context (`emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed`).

## 5. Functional Requirements

| ID | Milestone | Requirement |
|---|---|---|
| M1 | Audit | Load the data (`sep=";"`), remove exact duplicates, report the row count, the subscription rate, the `"unknown"` count per column, the share of `pdays = 999`. Rebuild the **year** of each contact from the row order and report the number of contacts and the subscription rate per year |
| M2 | Leakage | Identify the leaking column from the documentation; measure the cross-validated ROC AUC of logistic regression with and without it; exclude it from all later work |
| M3 | Compare | Split 80/20 (stratified, `random_state=42`). With 5-fold stratified cross-validation on the training set, compare a baseline (`DummyClassifier(strategy="prior")`), logistic regression and gradient boosting, on ROC AUC, average precision and precision at 10% |
| M4 | Tune | Random search (20 trials) on the gradient boosting pipeline; compare the tuned model with logistic regression fold by fold, and choose your final model |
| M5 | Test once | Train the chosen model on the whole training set; report test ROC AUC, average precision, precision in the top 10% and **lift** (precision at 10% divided by the overall subscription rate) |
| M6 | Reality check | (a) Train a "timing only" model that uses only `month` and the five economic indicators, and compare its test ROC AUC with your model's. (b) Compute your model's ROC AUC **inside each month** of the test set (months with at least 100 test contacts) and average it. (c) Train on the first 80% of the rows in date order and test on the last 20%; report ROC AUC, mean predicted probability against the actual rate, and the share of future contacts whose economic indicators lie outside the range seen in training |
| M7 | Report | A `REPORT.md` of one page for the marketing team: results, what the score measures, limits, and your recommendation |

## 6. Non-Functional Requirements

- **No leakage:** every preprocessing step lives inside a scikit-learn pipeline; the leaking column is never a feature; the test set is used once, in M5 (M6 is an analysis of the chosen model, not a new round of model selection).
- **Reproducible:** fixed random seeds; `uv sync` and `uv run python run_project.py` reproduce every number in your report.
- **Tested:** the cleaning functions (year reconstruction, duplicates, target encoding, the `pdays` sentinel) and your metric functions have unit tests that run in seconds on small hand-made DataFrames, without the real file.
- **Clean:** `ruff check` passes.
- **Runtime:** the whole project runs in a few minutes on a laptop (use `n_jobs=-1` for cross-validation and the search).

## 7. Technology Stack

Python 3.13, uv, pandas 3, NumPy, scikit-learn 1.8 or later, SciPy (for `loguniform` and `randint`), pytest, Ruff.

## 8. Design

```mermaid
flowchart LR
    RAW[(bank-additional-full.csv)] --> BD[bank_data.py<br/>download, clean, add_period]
    BD --> RUN[run_project.py<br/>M1 to M6]
    MOD[modeling.py<br/>pipelines, precision at k,<br/>within-month AUC] --> RUN
    RUN --> REP[REPORT.md]
```

`bank_data.py` knows the file: download, cleaning, column groups. `modeling.py` knows scikit-learn: pipelines and metrics, as pure functions that are easy to test. `run_project.py` runs the milestones in order and prints the numbers you put in the report.

## 9. Folder Structure

```text
03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-02/bank-campaign/
├── pyproject.toml
├── uv.lock
├── .python-version
├── README.md
├── REPORT.md
├── bank_data.py
├── modeling.py
├── run_project.py
├── data/                  ← downloaded file, not committed (add data/ to .gitignore)
└── tests/
    └── test_bank.py
```

## 10. Setup

```bash
cd "03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-02"
uv init --no-package --python 3.13 bank-campaign
cd bank-campaign
rm main.py                       # created by uv init; this project uses run_project.py
uv add numpy pandas scikit-learn scipy
uv add --dev pytest ruff
mkdir -p data tests && echo "data/" >> .gitignore
```

`--no-package` creates a project of plain scripts (no `src/` layout, no build system), which suits an analysis project. Add this to `pyproject.toml` so that the tests can import your modules:

```toml
[tool.pytest.ini_options]
pythonpath = ["."]
testpaths = ["tests"]
```

Download the data. The UCI archive contains two zip files; the one you need, `bank-additional.zip`, contains `bank-additional/bank-additional-full.csv` and the documentation:

```bash
curl -L -o data/bank-marketing.zip "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip"
unzip -o data/bank-marketing.zip bank-additional.zip -d data
unzip -o -j data/bank-additional.zip "bank-additional/bank-additional-full.csv" "bank-additional/bank-additional-names.txt" -d data
```

(Stretch: write a `download()` function in Python that does the same with `urllib.request` and `zipfile`, so that the project needs no manual step.)

## 11. Step-by-Step Implementation

### Task 1: Load and clean (M1) · 25 min

Write `clean(raw)` in `bank_data.py`: drop exact duplicates (keep the row order), add the year and the month as a period, convert `y` into a 0/1 column `subscribed`, and replace the sentinel `pdays = 999` by a missing value (the imputer's missing indicator then becomes the "never contacted before" flag). Keep `"unknown"` as a category of its own: it is information ("the client did not tell us"), not an error.

<details>
<summary>Hint: rebuilding the year</summary>

Map month names to numbers (`"jan"` to 1, ..., `"dec"` to 12). Because the rows are in date order, the month number only goes **down** when a new year starts (for example from 12 to 3). So `year = 2008 + (month.diff() < 0).cumsum()`. Check your result: the first row must be in May 2008 and the last one in November 2010. `pd.PeriodIndex.from_fields(year=year, month=month, freq="M")` builds a proper monthly period.

</details>

Write the unit tests first, on a hand-made DataFrame of five or six rows: months going down start a new year, an unknown month name raises an error, duplicates disappear, `pdays = 999` becomes missing.

Then print the audit. Look closely at the number of contacts and the subscription rate per year. Write down what you see, and keep it in mind for M6.

### Task 2: Find the leak (M2) · 15 min

The documentation names a column that "highly affects the output target" but "is not known before a call is performed". Build a logistic regression pipeline (Lesson 2.6) with and without it, and compare their cross-validated ROC AUC on the training set. Then remove it for good.

### Task 3: Pipelines and comparison (M3) · 30 min

In `modeling.py`, write a function that returns the preprocessing `ColumnTransformer` for given lists of numerical and categorical columns (median imputation with missing indicator and scaling for numbers, one-hot encoding with `handle_unknown="ignore"` for categories), and two functions that return a logistic regression pipeline and a gradient boosting pipeline (early stopping, as in Lesson 2.4). Reuse your `precision_at_top_share` scorer from Exercise 2.7.1.

Use `cross_validate` with the three metrics and print mean and standard deviation for the three models.

<details>
<summary>Hint: dense output</summary>

`HistGradientBoostingClassifier` does not accept sparse matrices. `OneHotEncoder` returns a sparse matrix when the output is mostly zeros; pass `sparse_output=False`.

</details>

### Task 4: Tune and choose (M4) · 25 min

Run a `RandomizedSearchCV` with 20 trials on the boosting pipeline (learning rate, number of leaves, minimum leaf size, L2 regularization; see Lesson 2.7, Step 3). Compare the tuned model and logistic regression on the same folds. Did tuning change much? Choose a final model and write down why.

### Task 5: The final test (M5) · 10 min

Fit your final model on the training set and evaluate it once on the test set: ROC AUC, average precision, precision in the top 10% (k = 10% of the test clients) and lift.

### Task 6: Reality check (M6) · 30 min

Your model probably looks good after M5. Now challenge it.

- **(a) What does the score measure?** Train a model with only `month` and the five economic indicators (no information about the client at all) on the same training set, and compare its test ROC AUC with your model's.
- **(b) Ranking clients in the same campaign.** The team calls the best clients of the **current** list: all those clients share the same month and the same economic context. Write `within_period_auc(y_true, scores, periods)`, which computes the ROC AUC separately inside each month of the test set (skip months with fewer than 100 contacts or with a single class) and returns the average weighted by the number of contacts. Compute it for your model.
- **(c) The next campaigns.** Train your pipelines on the first 80% of the rows (in the file's order) and evaluate on the last 20%. Compare the mean predicted probability with the actual subscription rate of the test period, and compute, for each economic indicator, the share of future contacts whose value lies outside the training range.

Explain each result in two or three sentences before moving on.

<details>
<summary>Hint: what to look for</summary>

Compare the "timing only" score with your model's. Then compare the within-month ROC AUC with the overall one: if the overall score is much higher, part of it comes from telling **months** apart, not clients. In (c), remember what trees do with values outside the range they were trained on (Chapter 6).

</details>

### Task 7: Report (M7) · 15 min

Write `REPORT.md` for the marketing team, in plain language, one page: what was done, the M5 results (lift), what the reality check showed, and a recommendation. Answer the team's two questions explicitly.

## 12. Testing Strategy

| Level | What | How |
|---|---|---|
| Unit | `add_period`, `clean` | Hand-made DataFrames of a few rows: year change, unknown month, duplicates, sentinel, target |
| Unit | `precision_at_k`, `precision_at_top_share`, `within_period_auc` | Small arrays with known answers, including a case where two periods have very different score levels but a perfect ranking inside each |
| Error paths | Invalid `k`, no usable period | `pytest.raises` |
| Integration | The real file, if downloaded | `pytest.mark.skipif(not DATA.exists(), ...)`: row count after deduplication, first and last period |

## 13. Common Problems

| Problem | Cause | Fix |
|---|---|---|
| Only one column after `read_csv` | The file uses semicolons | `pd.read_csv(path, sep=";")` |
| `TypeError: Sparse data was passed` with boosting | One-hot output is sparse | `OneHotEncoder(..., sparse_output=False)` |
| Cross-validated ROC AUC above 0.93 | The leaking column is still a feature | Remove it from the numerical column list |
| Years wrong or more than three years | Rows sorted or shuffled before rebuilding the year | Rebuild the year on the original order, before any split |
| `pdays` dominates the logistic regression | The sentinel 999 was kept as a number | Replace it by a missing value; let the imputer add the indicator |
| The search takes very long | Sequential fits | `n_jobs=-1`; keep 20 trials and 5 folds |

## 14. Expected Final Result

- `uv run pytest` passes (at least five unit tests, in a few seconds) and `uv run ruff check .` is clean.
- `uv run python run_project.py` prints the results of M1 to M6 in a few minutes.
- Your numbers should be close to these ranges (exact values depend on your choices): about 41,176 rows after deduplication and an 11.3% subscription rate; cross-validated ROC AUC around 0.93 **with** the leaking column and around 0.79 to 0.80 without; precision in the top 10% around 0.5, a lift between 4 and 5 on the test set.
- A `REPORT.md` that a marketing manager can read in three minutes, and that does not overstate what the model can do.

## 15. Stretch Goals

1. **Download in code:** a `download()` function that fetches the archive and extracts the file from the nested zip, skipping the download when the file already exists.
2. **Native categories:** use `HistGradientBoostingClassifier(categorical_features="from_dtype")` with the categorical columns converted to the `category` dtype instead of one-hot encoding (Lesson 2.4, Step 4), and compare.
3. **Rolling evaluation:** train on all data before each month of 2009 and 2010 and evaluate on that month only; plot the ROC AUC and the subscription rate month by month. The authors of the original study, which used a larger version of this data (2008 to 2013), evaluated their models in this way: a rolling window over the most recent contacts.
4. **Client-only model:** train a model without the timing information (no month, no economic indicators) and compare its within-month ROC AUC with your model's. What does the difference tell you about the information available on the clients?
