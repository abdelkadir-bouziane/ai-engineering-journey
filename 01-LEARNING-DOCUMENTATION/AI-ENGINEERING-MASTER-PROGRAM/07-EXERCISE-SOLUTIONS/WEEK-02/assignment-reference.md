# Week 2 Assignment: Reference Notes

> Read these notes after submitting your own report. They show the decisions that matter most, the reference results on the Bordeaux snapshot of 17 September 2026, and what a strong report says. The reference code is in [code/price-model/](code/price-model/): `price_model.py` (features, pipelines, metrics), `run_comparison.py` (every number below, about 30 seconds) and 5 unit tests.

```bash
cd 07-EXERCISE-SOLUTIONS/WEEK-02/code/price-model
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" pytest
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" python run_comparison.py path/to/listings.csv.gz
```

## 1. Features and Availability

### Columns that contain the price

| Column | Check | Why it leaks |
|---|---|---|
| `price_quote_price_per_night` | Equal to `price` for all 7,722 priced listings | It **is** the price |
| `price_quote_total_price`, `price_quote_raw` | The quote for a specific stay, from which the price is computed | The price in another form |
| `estimated_revenue_l365d` | Exactly `price * estimated_occupancy_l365d` for every priced listing | Computed from the price |

### Columns that do not exist yet for a new listing

`number_of_reviews` and the other review counts, all `review_scores_*`, `reviews_per_month`, `first_review` and `last_review`, `estimated_occupancy_l365d`, and the availability columns (they describe the calendar of a listing that is already on the market). In the modeling table, 12.7% of listings have no review at all, so review scores would also be missing for many listings; but the main reason to exclude them is the scenario: the pricing assistant serves listings that are not yet published.

Host information (`calculated_host_listings_count`, `host_is_superhost`, `hosts_time_as_host_years`) is known for an existing host who publishes a new listing; for a brand-new host, the assistant would use default values. A strong report mentions this nuance.

### Extreme prices

7,722 listings have a price; the 99th percentile is about 700 euros and the maximum 11,499 euros. The reference excludes the 24 listings above 1,000 euros per night (0.3%): they are luxury properties or entry errors that the start-up's customers do not represent, and a handful of them would dominate squared-error metrics. Excluding them is a scoping decision that the report must state ("the assistant is designed for listings up to 1,000 euros per night").

### What `price` means

```text
                                         listings  median_price
min_nights_28_plus monthly_priced_quote
False              False                     7223         111.1
                   True                        17          46.1
True               True                       458          59.6
```

Inside Airbnb's `price` comes from a **quote for a specific stay**. For listings that require stays of 28 nights or more, the quote is a discounted monthly rate divided by the number of nights: their "nightly price" (median 60 euros) is not comparable with the nightly price of short stays (median 111 euros). The target mixes two concepts. This explains why `minimum_nights` is the third most important feature below. A strong report notices it and either keeps these listings with a clear warning or, better for a nightly pricing assistant, models short stays only (a stretch improvement).

## 2. Reference Results

Modeling table: 7,698 listings (priced, at most 1,000 euros), split 6,158 / 1,540. Five-fold cross-validation on the training set:

```text
median baseline    MAE  74.6 +/- 2.6 EUR   log RMSE 0.674   R2 -0.094   fit 0.0 s
ridge              MAE  42.1 +/- 1.6 EUR   log RMSE 0.381   R2 0.597   fit 0.1 s
random forest      MAE  38.5 +/- 2.0 EUR   log RMSE 0.343   R2 0.636   fit 1.3 s
gradient boosting  MAE  37.9 +/- 1.6 EUR   log RMSE 0.335   R2 0.654   fit 1.1 s
```

**Choice:** gradient boosting. It is the best on all three metrics and as fast as the forest; the forest is close (0.6 euros, well within one standard deviation), and Ridge is clearly behind (4 euros). The baseline's negative R squared is expected: it predicts the **median** of the log price, not the mean of the price, which is what R squared compares with.

**Do the metrics agree?** Here, yes. Without the 1,000-euro cap, they do not:

```text
== the same comparison without the 1,000-euro cap (ridge and boosting)
ridge              MAE  49.6 EUR   R2 0.377
gradient boosting  MAE  46.2 EUR   R2 0.334
```

R squared ranks Ridge first while the MAE ranks boosting first, because 24 listings priced at up to 11,499 euros dominate squared errors: whichever model happens to be less wrong on them wins on R squared. This is the strongest argument for choosing the metric before comparing models, and for MAE in this scenario.

### Test set, once

```text
test MAE 40.2 EUR, log RMSE 0.350, median price 107 EUR
share of test listings within 25% of their price: 58.9%
```

The test MAE is slightly worse than the cross-validated one (40.2 against 37.9), within what the fold spread and a test set of 1,540 listings allow.

### Error analysis

```text
                 listings  median_price    mae
room_type
Entire home/apt      1189         123.5   45.4
Hotel room              2         274.5  123.5
Private room          346          60.0   21.7
Shared room             3          31.0   34.6
             median_price  mean_predicted  mean_actual   mae
price_band
Q1 cheapest          54.3            65.0         52.3  14.8
Q2                   87.0            97.0         88.1  20.6
Q3                  135.0           139.0        135.4  30.0
Q4 dearest          270.6           257.6        312.6  95.4
```

- **Errors grow with the price**, so the MAE in euros hides that the relative error is similar across bands (the log RMSE of 0.35 corresponds to errors of roughly 30 to 40%).
- **Shrinkage toward the middle:** the model overestimates the cheapest listings (65 predicted against 52 actual) and underestimates the most expensive (258 against 313). This is the typical behavior of a model that cannot see what makes a listing exceptional (view, decoration, exact location): it pulls predictions toward the average. For the start-up, it means the assistant will tend to under-price premium listings.
- **Hotel and shared rooms** have 2 and 3 test listings: no conclusion is possible, and the report should say the assistant does not cover them.

### Permutation importance (test set, increase of the MAE in euros)

```text
bedrooms          13.8
accommodates      13.5
minimum_nights     5.2
longitude          2.6
room_type          2.5
bathrooms          2.4
```

Size dominates (bedrooms and guests, which are correlated, so each one's importance is understated, as in Exercise 2.4.1). `minimum_nights` is third because of the monthly-rate quotes described above, a **data definition** effect, not a pricing rule. Location appears through longitude and the neighbourhood. These values describe what the model uses, not what causes prices.

### Leakage, demonstrated

```text
with estimated_revenue_l365d      CV MAE  37.3 EUR
with revenue + occupancy          CV MAE  23.6 EUR
with price_quote_price_per_night  CV MAE   1.4 EUR
```

The most instructive result of the assignment. Revenue **alone** barely changes the score (37.9 to 37.3): it equals price times occupancy, and 27.1% of priced listings have zero estimated occupancy, hence zero revenue whatever their price; trees cannot divide by an occupancy they do not see. Add the occupancy, and the model can reconstruct the price approximately: the MAE falls to 23.6 euros, a spectacular "improvement". The price quote gives the answer directly (1.4 euros).

Lesson: **a leaking column does not always produce a suspicious score.** Leakage is detected by asking how each column is produced (Lesson 2.6, Step 1), not only by watching for scores that are too good. A single leaking column can look harmless until it is combined with another one.

## 3. What a Strong Report Says

1. **How accurate?** About 40 euros of average error for a median price of about 107 euros; 59% of predictions within 25% of the actual price. Good enough for a first suggestion, not for an automatic price.
2. **Which model?** Gradient boosting, with the comparison table and the spread, and a sentence on why the metric was chosen before the comparison.
3. **Where reliable?** Ordinary entire homes and private rooms up to a few hundred euros. Not reliable for premium listings (systematically under-priced), long-stay listings (different price concept), hotel and shared rooms (too few examples), or listings above 1,000 euros (excluded).
4. **Limits:** one city, one snapshot (prices are seasonal and the quote dates vary), the target is a quote rather than a booked price, and the features miss what makes a listing special (photos, description, view). Natural next steps: prediction intervals (stretch goal 2), separate treatment of long stays, text features from the description (later in the program, with embeddings).

## 4. Common Weaknesses

| Weakness | Why it matters |
|---|---|
| Using review scores or availability "because they improve the score" | The scenario is about listings that do not exist yet: the model would be unusable |
| Not checking the `price_quote_*` columns | A near-perfect model that is useless, or a subtle leak through revenue and occupancy |
| Training on the raw price | Skewed target: the model chases expensive outliers; the log target with predictions in euros solves it |
| Reporting only R squared | Sensitive to a handful of extreme prices; MAE in euros is what hosts understand |
| Comparing models on different folds or after peeking at the test set | The comparison is not fair, or the test score is no longer an honest estimate |
| Treating permutation importance as causal ("adding a bedroom raises the price by...") | It measures what the model relies on, not the effect of changing a listing |
