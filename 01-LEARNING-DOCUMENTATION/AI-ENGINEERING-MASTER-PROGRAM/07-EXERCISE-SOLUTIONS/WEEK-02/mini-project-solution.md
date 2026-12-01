# Week 2 Mini-Project Solution: bank-campaign

> Read this after building your own version. The complete reference project is in [code/bank-campaign/](code/bank-campaign/README.md): `bank_data.py`, `modeling.py`, `run_project.py`, 7 tests and the [sample report](code/bank-campaign/REPORT.md). All numbers below come from `uv run python run_project.py` (2026-12-01, scikit-learn 1.9.1, about 2 minutes on a 12-core laptop).

```bash
cd 07-EXERCISE-SOLUTIONS/WEEK-02/code/bank-campaign
uv sync
uv run python -c "import bank_data; print(bank_data.download())"
uv run pytest
uv run python run_project.py
```

## 1. Design Decisions

| Decision | Why |
|---|---|
| Rebuild the year from the row order, before anything else | The file is documented as ordered by date, but has no year column. Without the year, you cannot see the most important property of this data (M1) or split by time (M6) |
| Keep `"unknown"` as a category | It is information ("the client did not answer"), and for `default` it is far more common (8,597) than `"yes"` (3) |
| `pdays = 999` becomes a missing value | 999 is not a number of days; as a number, it would dominate the scaled feature. The imputer's missing indicator becomes the "never contacted before" flag automatically |
| `duration` is never a feature | It is only known after the call, and the call's outcome is known at the same moment |
| One-hot encoding with `sparse_output=False` for both models | One preprocessing function for both models; `HistGradientBoostingClassifier` needs dense input |
| Random stratified split for M3 to M5, time split for M6 | M3 to M5 follow the standard protocol of the lessons; M6 questions it |

## 2. The Interesting Parts of the Code

### Rebuilding the year

```python
def add_period(df: pd.DataFrame) -> pd.DataFrame:
    month = df["month"].map({name: number for number, name in enumerate(MONTHS, start=1)})
    if month.isna().any():
        raise ValueError(f"unexpected month values: {sorted(df.loc[month.isna(), 'month'].unique())}")
    year = 2008 + (month.diff() < 0).cumsum()
    return df.assign(year=year.astype(int), period=pd.PeriodIndex.from_fields(year=year, month=month, freq="M"))
```

`month.diff() < 0` is `True` exactly where the month number goes down, which in a date-ordered file means a new year; the cumulative sum counts the years passed. The check on unknown months matters: a typo (`"mai"`) would otherwise become a missing value and silently break the count. This works only on the original row order, so it must run before any split or shuffle.

### Ranking quality inside each month

```python
def within_period(y_true, scores, periods, metric, min_rows=100):
    frame = pd.DataFrame({"y": np.asarray(y_true), "score": np.asarray(scores), "period": np.asarray(periods)})
    sizes, values = [], []
    for _, group in frame.groupby("period"):
        if len(group) >= min_rows and group["y"].nunique() == 2:
            sizes.append(len(group))
            values.append(metric(group["y"].to_numpy(), group["score"].to_numpy()))
    if not sizes:
        raise ValueError("no period has enough rows with both classes")
    return float(np.average(values, weights=sizes)), len(sizes)
```

The unit test that matters: two periods where the ranking is perfect inside each one, but one period has much higher scores. The overall ROC AUC mixes the two levels; the within-period ROC AUC is exactly 1.0. That is the distinction M6 is about.

## 3. Results

### M1: audit

```text
raw rows 41188, exact duplicates 12, clean rows 41176
subscription rate 0.113
'unknown' values: {'job': 330, 'marital': 80, 'education': 1731, 'default': 8597, 'housing': 990, 'loan': 990}
pdays = 999 (never contacted): 96.3%; default = 'yes': 3 clients
      contacts   rate
year
2008     27682  0.048
2009     11436  0.195
2010      2058  0.521
```

The table by year is the key finding of the audit, and many solutions miss it: the bank made **thirteen times fewer calls** in 2010 than in 2008, and the success rate rose **ten times**. Whatever caused it (the financial crisis and falling interest rates, a change of strategy toward fewer, better-targeted calls, or both), the data is not stationary.

### M2: leakage

```text
logistic regression with duration     ROC AUC = 0.934
logistic regression without duration  ROC AUC = 0.789
```

`duration` alone lifts the score by 0.15. The documentation says why: a call that lasts 0 seconds cannot end in a subscription, and the duration is only known when the call is over, together with the result. When you read an analysis of this dataset that reports a ROC AUC above 0.9, check first whether it used `duration`.

### M3 and M4: comparison and tuning

```text
baseline              roc_auc 0.500 +/- 0.000  avg_precision 0.113 +/- 0.000  top_10% 0.108 +/- 0.015
logistic regression   roc_auc 0.789 +/- 0.008  avg_precision 0.451 +/- 0.024  top_10% 0.490 +/- 0.020
gradient boosting     roc_auc 0.797 +/- 0.009  avg_precision 0.461 +/- 0.023  top_10% 0.505 +/- 0.015
best CV ROC AUC 0.798 with {'l2_regularization': 1.573, 'learning_rate': 0.048, 'max_leaf_nodes': 23, 'min_samples_leaf': 167}
per fold, tuned boosting minus logistic regression: [ 0.013 -0.004  0.013  0.009  0.012]
```

- The baseline's precision at 10% (0.108) is the subscription rate: its scores are all equal, so its "top 10%" is an arbitrary tenth of the clients.
- Gradient boosting is a little better than logistic regression on all three metrics. Tuning adds almost nothing (0.797 to 0.798): the defaults with early stopping were already good. A paired comparison shows boosting ahead in 4 of 5 folds by about 0.01. A defensible choice either way: boosting for the small gain, or logistic regression for simplicity. The reference keeps the tuned boosting model.

### M5: the final test

```text
test ROC AUC 0.813, average precision 0.492
top 10% of the test list (824 clients): 52.5% subscribe, against 11.3% on average (lift 4.7)
```

By the standard protocol of the lessons, this is an excellent result: calling the top 10% would make agents almost five times more productive.

### M6: the reality check

```text
all features  test ROC AUC 0.813   within-month ROC AUC 0.576 (9 months)   lift 4.7 overall, 1.8 within months
timing only   test ROC AUC 0.807   within-month ROC AUC 0.588 (9 months)   lift 4.6 overall, 1.7 within months
client only   test ROC AUC 0.737   within-month ROC AUC 0.545 (9 months)   lift 3.6 overall, 1.5 within months
time split: train 2008-05 to 2009-05 (rate 0.064), test 2009-05 to 2010-11 (rate 0.308)
logistic regression  future ROC AUC 0.748, mean predicted 0.254, top 10% 0.567
tuned boosting       future ROC AUC 0.580, mean predicted 0.065, top 10% 0.447
share of future contacts outside the training range: {'emp.var.rate': '35%', 'cons.price.idx': '31%', 'cons.conf.idx': '33%', 'euribor3m': '99%', 'nr.employed': '60%'}
```

**(a) What does the score measure?** A model that knows nothing about the client, only the month and the economic indicators, reaches 0.807, almost the full model's 0.813. Because the subscription rate varied from 3% to over 50% between periods, and the economic indicators identify the period almost exactly (several of them change daily or monthly), recognizing **when** a contact happened is enough to rank most contacts correctly in a random test set that mixes all periods.

**(b) Ranking clients in the same campaign.** Inside a month, all contacts share the same timing, so only client information can help. The full model's within-month ROC AUC is only 0.576, and the lift in the top 10% of a month falls from 4.7 to 1.8. The timing-only model does about as well inside months (0.588): the indicators still vary from day to day within a month, so even there part of the signal is timing. The client-only model, the honest measure of what the client data says, reaches 0.545. That is the uncomfortable conclusion: **with these columns, the model knows much more about when calls succeed than about who will say yes.**

**(c) The next campaigns.** Trained on the first 80% of the rows (May 2008 to May 2009, 6.4% success) and tested on the rest (30.8% success), the tuned boosting model collapses to 0.580 and predicts 6.5% on average. Trees cannot extrapolate: for 99% of the future contacts, the euribor rate is lower than any value seen in training, so every one of them falls into the same edge leaves. Logistic regression degrades less (0.748), because a linear model extends a trend beyond the training range. In this case, extending the trend happened to help; that cannot be relied on.

### Why this matters beyond this dataset

- A random split assumes that the future looks like a random sample of the past. When the data drifts over time, it measures something else, and the score can be very optimistic. In production, you always predict the future: evaluate with a time split whenever the data has a time order (Chapter 5, section 5.6; Week 14 covers monitoring).
- The same trap exists in LLM evaluation (Week 13): a benchmark score can come from something other than the ability you care about (for example, a test set drawn from the same period or source as the training data).
- Asking "what exactly does this number measure, for the decision we will make with it?" is the most valuable habit of this project.

## 4. Common Mistakes Seen in This Mini-Project

| Mistake | Consequence |
|---|---|
| Keeping `duration` | A ROC AUC of about 0.93 and a model that cannot be used before calling anyone |
| Rebuilding the year after a shuffle or a split | Wrong years; the time analysis becomes meaningless |
| Treating `pdays = 999` as a number | A distorted feature dominated by the sentinel |
| Dropping rows with `"unknown"` | 26% of the data lost (mostly because of `default`), and a sample that no longer represents the clients the bank calls |
| Reporting the M5 lift as the expected campaign result | Overstates the gain within a campaign by a factor of about 2.5 |
| Changing the model after looking at the M6 results, then reporting the M5 numbers | The test set is no longer an unbiased estimate; M6 is an analysis, not a new selection round |

## 5. Going Further

- **Rolling evaluation (stretch goal 3):** train on all months before each month of 2009 and 2010 and evaluate on that month. It shows month by month how quickly the model goes stale, and it is the evaluation protocol the dataset's authors used on their larger data.
- **Native categories (stretch goal 2):** with `categorical_features="from_dtype"`, the model splits on categories directly; compare its scores and fit time with the one-hot version.
- **Calibration under drift:** after a time split, the probabilities are far off even when the ranking survives. A model used to forecast the number of subscriptions would need recalibration on recent data (Lesson 2.7, Step 8).
