# Week 2 Assignment: Which Model Prices a Listing Best?

| | |
|---|---|
| **Time** | 2 hours (core), plus stretch goals |
| **Uses** | Lessons 2.1 to 2.7, and your Week 1 cleaning code for Inside Airbnb |
| **Data** | [Inside Airbnb](https://insideairbnb.com/get-the-data/) listings for one city, the same file as in Week 1 (real, public data, CC BY 4.0 license) |
| **Deliverable** | A model comparison report (`REPORT.md`) and the code that reproduces every number in it |
| **Reference notes** | [07-EXERCISE-SOLUTIONS/WEEK-02/assignment-reference.md](../../07-EXERCISE-SOLUTIONS/WEEK-02/assignment-reference.md) (after you finish) |

## 1. The Scenario

After your Week 1 market report, a property-management start-up contacts the same city team. It wants to offer new hosts a **pricing assistant**: a host describes an apartment that is not yet published (location, size, amenities) and receives the typical nightly price of similar listings. Before building anything, the start-up wants a short, honest report that answers three questions:

1. How accurately can a nightly price be predicted from the information a host has **before** publishing?
2. Which kind of model should be used, and why?
3. For which listings is the prediction reliable, and for which is it not?

This is a **regression** problem, which complements the classification work of the mini-project, and the deliverable is the kind of comparison report you will write many times as an AI engineer.

## 2. The Data

Use the `listings.csv.gz` file of Week 1. The self-check values below use **Bordeaux, snapshot of 17 September 2026** (12,063 listings). Reuse your Week 1 parsing functions (price, bathrooms, amenities, booleans) or the ones in the Week 1 reference notes.

**Before choosing features, apply the two availability questions of Lesson 2.6 to every column you consider:**

- **Is it computed from the price?** Some columns of recent Inside Airbnb snapshots are. Find them (compare their values with the price) and never use them.
- **Does it exist for a listing that is not yet published?** A new listing has no reviews, no occupancy history and no booking calendar yet. The pricing assistant cannot use such columns, even if they would improve the score.

## 3. What to Build

Work in `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-02/price-model/`, with the week's environment or a new uv project (pandas, scikit-learn, matplotlib). Structure the code as in the mini-project: one module with the feature and model functions, one script that runs the comparison and prints every number of the report.

## 4. Tasks

### Task 1: Features and availability (25 min)

1. Build one row per listing with the target `price` (parsed) and at least these features: room type, neighbourhood, property type, number of guests (`accommodates`), bedrooms, beds, bathrooms and the shared-bathroom flag, latitude and longitude, minimum nights, the host's number of listings, superhost status, host years (`hosts_time_as_host_years`), the number of amenities, and three amenity flags of your choice.
2. List the columns you **excluded** because of leakage or availability, with one reason each. Include the columns computed from the price, and show the check that proves it (for example the share of rows where the column equals the price, or price multiplied by another column).
3. Keep only priced listings. Decide what to do with extreme prices (look at the 99th percentile and the maximum), and justify the rule in one sentence.
4. Find out what `price` means. Compare the median price of listings with a minimum stay of 28 nights or more with the others, and read the `price_quote_raw` value of one of them. Write down what you conclude about the target.

### Task 2: Protocol (15 min)

Write down, **before** training any model, how you will compare models, and keep to it:

- A test set of 20% (`random_state=42`), used once, at the end.
- 5-fold cross-validation on the training set (`KFold(n_splits=5, shuffle=True, random_state=0)`).
- The target is skewed: train on `log(price)` and predict in euros with `TransformedTargetRegressor(regressor=..., func=np.log, inverse_func=np.exp)`.
- The primary metric is the **mean absolute error in euros** (easy to explain to hosts). Also report the RMSE of the log prices (about the typical relative error) and R squared.

### Task 3: Compare four models (35 min)

With pipelines (Lesson 2.6), compare with cross-validation:

1. a median baseline (`DummyRegressor(strategy="median")`),
2. a regularized linear model (`RidgeCV` with one-hot categories and scaled numbers),
3. a random forest,
4. gradient boosting (`HistGradientBoostingRegressor` with early stopping).

Report a table with the mean and standard deviation of each metric, and the mean fit time. Do the three metrics rank the models in the same order? If not, explain why.

### Task 4: Test once, then explain (30 min)

1. Train your chosen model on the whole training set and evaluate it once on the test set.
2. **Error analysis:** compute the MAE by room type and by price quartile (`pd.qcut` on the actual price). Also compare the mean predicted price with the mean actual price in each quartile. What pattern do you see at the two ends?
3. **Importance:** compute permutation importance on the test set with `scoring="neg_mean_absolute_error"` and list the top six features with their effect in euros.
4. Compute the share of test listings whose prediction is within 25% of the actual price.
5. **Leakage, demonstrated:** add `estimated_revenue_l365d` as a feature and report the cross-validated MAE; then add it together with `estimated_occupancy_l365d`. Explain the difference. Do not keep them.

### Task 5: Report (15 min)

Write `REPORT.md` for the start-up (one to two pages): data and exclusions, the comparison table, your choice and why, the test result, where the model is reliable and where it is not, and limitations. Answer the three questions of the scenario explicitly.

## 5. Self-Check Values (Bordeaux, Snapshot of 17 September 2026)

Small differences come from different, justified decisions (feature set, outlier rule); large differences usually reveal a bug.

| Check | Value |
|---|---|
| Priced listings | 7,722 |
| Listings above 1,000 euros per night | 24 |
| Columns that contain the price in another form | 4: `price_quote_price_per_night` (equal to `price` for every priced listing), `price_quote_total_price` and `price_quote_raw` (the quote the price comes from), and `estimated_revenue_l365d` (exactly `price * estimated_occupancy_l365d`) |
| Priced listings with a minimum stay of 28 nights or more | 458, median price about 60 euros (about 111 for the others) |
| Cross-validated MAE of the median baseline (prices up to 1,000 euros) | about 75 euros |
| Cross-validated MAE of the best model | between 35 and 40 euros |

## 6. Grading Rubric (100 points)

| Area | Points | What earns full marks |
|---|---|---|
| Features and availability | 20 | Leaking columns found and proven; columns not available before publication excluded with reasons; outlier rule justified |
| Protocol | 15 | Written before training; test set used once; log target with predictions in euros; folds identical for all models |
| Comparison | 20 | Four models in pipelines; mean and spread of each metric; disagreements between metrics explained |
| Error analysis and explanation | 25 | Segment errors and the quartile pattern interpreted correctly; permutation importance read as "what the model uses", not as causes; leakage demonstrated |
| Report | 15 | Answers the three questions; states where the model should not be trusted; no claim stronger than the evidence |
| Code | 5 | One command reproduces every number; functions in a module; Ruff passes |

70 points or more passes. Record your score in the progress tracker.

## 7. Stretch Goals

1. **Tune the winner** with `RandomizedSearchCV` (20 trials) and check, with a paired comparison on the same folds, whether tuning is worth it.
2. **Prediction intervals:** train two extra gradient boosting models with `loss="quantile"` and `quantile=0.1` and `0.9` (on the price, not the log price) and report how often the actual test price falls between them. A host needs a range, not a single number.
3. **Location as a feature:** compare the model with and without latitude and longitude, and with and without the neighbourhood. Which representation of location does the model prefer?
4. **Second city:** run the same code on another city's snapshot and compare the errors. Which assumptions of your code broke?
