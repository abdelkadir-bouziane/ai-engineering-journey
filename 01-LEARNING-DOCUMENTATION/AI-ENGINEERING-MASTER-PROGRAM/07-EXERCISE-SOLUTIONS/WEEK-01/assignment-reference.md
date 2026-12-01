# Week 1 Assignment: Reference Notes

> Read these notes after submitting your own report. They are not a complete solution: they show the decisions that matter most, the parsing functions that are easy to get wrong, and the findings a strong report contains, using the Bordeaux snapshot of 17 September 2026.

## 1. Profiling Findings That Should Drive Your Decisions

| Finding | Consequence |
|---|---|
| 13 of 90 columns are completely empty (`host_since`, `host_response_rate`, `instant_bookable`, `bathrooms`, and others) | Drop them; do not build analyses on columns that older tutorials use |
| `price` is text (`"$75.81"`) and missing for 36% of listings | Parse it; investigate the missing values before deciding anything |
| `bathrooms` is empty but `bathrooms_text` is filled (`"1.5 baths"`, `"Shared half-bath"`) | Derive a number and a shared flag from the text |
| `amenities` is a JSON list stored as a string | Parse with `json.loads`; derive a count and keyword features |
| Booleans are `"t"`/`"f"` | Parse into a nullable boolean type |
| Two neighbourhood names lost their accents (`Saint-Aubin-de-Mdoc`, `Le Taillan-Mdoc`) and no name in the file contains any accented character | Report it; map to correct names if the report must be published |

### The missing prices are not random

```text
share of listings with a price, by availability over the next 365 days:
  availability = 0  ->  1.8%
  availability > 0  -> 91.2%
```

Listings with no availability (fully booked, paused or inactive) almost never have a price. This is **structural missingness**: the price is missing because there is nothing to price. Every price statistic therefore describes **available listings**, and the report must say so. Imputing prices would invent prices for listings that are not on the market; dropping the listings from *all* analyses would understate the size of the market. The right approach is to keep all listings for market-structure questions and use priced listings for price questions, stating it explicitly.

## 2. Parsing Functions (Tested on the Full File)

```python
def parse_price(series: pd.Series) -> pd.Series:
    text = series.astype("string").str.replace(r"[$,]", "", regex=True).str.strip()
    return pd.Series(pd.to_numeric(text.mask(text == ""), errors="coerce"),
                     index=series.index, dtype="float64")


def parse_bathrooms(text: pd.Series) -> pd.DataFrame:
    lower = text.astype("string").str.lower()
    number = pd.to_numeric(lower.str.extract(r"(\d+(?:\.\d+)?)")[0], errors="coerce")
    number = number.mask(number.isna() & lower.str.contains("half", na=False), 0.5)
    return pd.DataFrame({"bathrooms": number, "shared_bath": lower.str.contains("shared", na=False)})


def amenity_features(amenities: pd.Series, keywords: dict[str, str]) -> pd.DataFrame:
    lists = amenities.fillna("[]").map(json.loads)
    lowered = lists.map(lambda items: [i.lower() for i in items])
    out = {"amenity_count": lists.map(len)}
    for name, keyword in keywords.items():
        out[name] = lowered.map(lambda items, k=keyword: any(k in i for i in items))
    return pd.DataFrame(out)
```

Results on Bordeaux: `parse_bathrooms` gives a number for 99.93% of listings (the rest have no bathroom text at all), with 10.4% shared bathrooms; `"Half-bath"` and `"Shared half-bath"` contain no digit, hence the explicit 0.5 rule. Amenity features: Wi-Fi 93%, air conditioning 26.9%, dedicated workspace 43.5%, median of 30 amenities.

**A subtle bug to avoid** in `amenity_features`: inside a loop, a `lambda` that uses the loop variable `keyword` directly captures the *variable*, not its value, so every feature would test the *last* keyword. Binding it as a default argument (`k=keyword`) fixes the value at each iteration. Ruff's rule `B023` detects this bug.

## 3. Findings of a Strong Report

| Question | Bordeaux answer | What a strong report adds |
|---|---|---|
| Market structure | 9,332 entire homes (77%), 2,690 private rooms, few shared and hotel rooms; Centre ville has the most listings (1,687), followed by Bordeaux Sud (1,363) | Notes that the snapshot counts listings, not housing units, and includes inactive listings |
| Prices | Median 124 (entire homes) and 60 (private rooms), priced listings only; max 11,499 | Uses medians; flags extreme prices as outliers; ranks neighbourhoods only with 30+ priced listings, because small groups produce extreme medians by chance |
| Professional hosts | About 8.5% of listings belong to hosts with 10+ listings | Compares room types, prices, ratings and availability of their listings with the others |
| Quality | Ratings are very concentrated near 5 (median about 4.84 for non-superhosts, 4.90 for superhosts) | Notes the ceiling effect: ratings discriminate poorly when almost everyone scores above 4.7 |
| Activity | Strong link between availability and activity | Defines "active" explicitly and states its limits |
| Amenities | Median price is higher with air conditioning (about 136 versus 98) | Explains confounding: air conditioning is more common in larger or more upmarket entire homes, so the comparison mixes several effects; a fair comparison would at least control for room type and size (a regression in Week 2 does this) |

## 4. Common Weaknesses

- Dropping all rows with a missing price, then reporting the market size from the remaining rows.
- Ranking neighbourhoods by median price without a minimum count.
- Reporting mean prices pulled up by a few listings above 1,000.
- Presenting the air-conditioning comparison as "air conditioning increases the price by 38%".
- A report that shows charts without one sentence of interpretation each.
- Analysis code in a notebook with no tests for the parsers, so the next quarterly snapshot breaks silently.
