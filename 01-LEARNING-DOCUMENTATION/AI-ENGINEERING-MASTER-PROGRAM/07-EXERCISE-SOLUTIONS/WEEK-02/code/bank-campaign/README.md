# bank-campaign (reference solution)

Reference solution of the Week 2 mini-project: predict which bank clients will subscribe to a term deposit, using the UCI Bank Marketing data (`bank-additional-full.csv`), then check what the score really measures.

## Run

```bash
uv sync
uv run python -c "import bank_data; print(bank_data.download())"   # once, about 1 MB download
uv run pytest                                                       # 7 tests, about 2 seconds
uv run python run_project.py                                        # milestones M1 to M6, about 2 minutes
```

`download()` fetches `https://archive.ics.uci.edu/static/public/222/bank+marketing.zip` and extracts `bank-additional-full.csv` from the zip file it contains into `data/`. The data is not part of this repository: it is publicly available for research, and its authors ask users to cite Moro, S., Cortez, P. and Rita, P. (2014), *A data-driven approach to predict the success of bank telemarketing*, Decision Support Systems, 62, 22-31 (UCI DOI 10.24432/C5K306).

## Files

| File | Content |
|---|---|
| `bank_data.py` | Download, cleaning (duplicates, year rebuilt from the row order, target, `pdays` sentinel), column groups |
| `modeling.py` | Preprocessing, logistic regression and gradient boosting pipelines, precision at k, lift, metrics computed within each month |
| `run_project.py` | The milestones M1 to M6, printing every number used in the report |
| `tests/test_bank.py` | Unit tests on hand-made data, plus one test on the real file when it has been downloaded |
| `REPORT.md` | The one-page report for the marketing team (M7) |

Tested on 2026-12-01 with Python 3.13.18, scikit-learn 1.9.1, pandas 3.1.2, NumPy 2.5.5 and SciPy 1.18.1 (`uv.lock`).
