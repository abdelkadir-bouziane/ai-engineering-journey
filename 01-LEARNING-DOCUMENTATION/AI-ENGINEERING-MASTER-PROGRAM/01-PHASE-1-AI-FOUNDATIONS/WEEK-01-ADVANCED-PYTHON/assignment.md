# Week 1 Assignment: A Short-Term Rental Market Analysis App

| | |
|---|---|
| **Time** | 2.5 hours (core), plus stretch goals |
| **Uses** | Everything from Week 1, and your *datakit* mini-project |
| **Data** | [Inside Airbnb](https://insideairbnb.com/get-the-data/) listings for one city (real, public data, CC BY 4.0 license) |
| **Deliverable** | A small Python application that cleans the data and generates a report with findings and charts |
| **Reference notes** | [07-EXERCISE-SOLUTIONS/WEEK-01/assignment-reference.md](../../07-EXERCISE-SOLUTIONS/WEEK-01/assignment-reference.md) (after you finish) |

## 1. The Scenario

A city council's housing department asks you a practical question: **"What does the short-term rental market look like in our city, and who operates it?"** They want a reproducible report that an analyst can regenerate every quarter, when Inside Airbnb publishes a new snapshot, with one command.

This is a realistic first task for an AI engineer joining a team: before any model is built, someone must understand, clean and describe the data, and package that work so that it can be repeated.

## 2. The Data

Inside Airbnb publishes scraped data about Airbnb listings for many cities, under the Creative Commons Attribution 4.0 license (cite the source in your report). Choose one city on the [Get the Data](https://insideairbnb.com/get-the-data/) page and download **`listings.csv.gz`** (the detailed listings file). The examples and self-check values below use **Bordeaux, snapshot of 17 September 2026** (12,063 listings, 90 columns, about 6 MB compressed). Choose Bordeaux if you want to check your numbers; choose your own city if you prefer.

```bash
mkdir -p data
curl -L -o data/listings.csv.gz \
  "https://data.insideairbnb.com/france/nouvelle-aquitaine/bordeaux/2026-09-17/data/listings.csv.gz"
```

> **Note:** snapshot URLs change with each release. If this one no longer works, copy the current link from the Get the Data page. Columns also change between releases: in the Bordeaux snapshot used here, 13 columns are completely empty, including `host_response_rate`, `host_since` and `instant_bookable`, which many older tutorials rely on. **Profile first; never assume.**

Do not commit the data file to Git (add `data/` to `.gitignore`). Commit the download command instead.

## 3. What to Build

A uv project `airbnb-insights` in `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/airbnb-insights/`, structured like Lesson 1.2, using your datakit package as a local dependency:

```bash
uv init --python 3.13 airbnb-insights && cd airbnb-insights
uv add pandas pyarrow matplotlib seaborn pydantic
uv add --editable ../datakit
uv add --dev pytest ruff mypy pandas-stubs
```

The application has one command:

```bash
uv run airbnb-insights report data/listings.csv.gz --city Bordeaux --out report/
```

which writes:

```text
report/
├── report.md                 ← findings, tables and charts, readable on GitHub
├── cleaning_report.json      ← what the cleaning did, with counts
├── listings_clean.parquet    ← the cleaned data, for further analysis
└── figures/*.png             ← at least five charts
```

## 4. Tasks

### Task 1: Profile (20 min)

Run `datakit profile` on the file and write down the problems that matter for the questions in Task 3: column types, missing values, completely empty columns, suspicious values. Keep only the columns you need (about 20).

### Task 2: Clean (50 min)

Write a `cleaning.py` module of small pure functions, using datakit where it fits, that at least:

1. **Parses `price`** (`"$1,250.00"`) into a float. Decide what to do with missing prices, after checking **which** listings lack a price (hint: compare listings with and without availability).
2. **Parses booleans** stored as `t`/`f` (for example `host_is_superhost`, `has_availability`).
3. **Parses `bathrooms_text`** (`"1.5 baths"`, `"1 shared bath"`, `"Half-bath"`) into a number of bathrooms and a `shared_bath` flag. Values without a number need a rule.
4. **Parses `amenities`** (a JSON list stored as text) into a count of amenities and at least two boolean features of your choice (such as Wi-Fi, air conditioning, dedicated workspace).
5. **Parses dates** (`last_review`, `first_review`) and derives an `active` flag (for example at least one review in the last 12 months, using `number_of_reviews_ltm`).
6. **Flags price outliers** instead of deleting them, and removes only impossible values, if any.
7. **Validates** the result with explicit checks (unique `id`, prices positive, ratings between 0 and 5, and so on) and writes a cleaning report with counts.

### Task 3: Analyze (50 min)

Answer these questions in `report.md`, each with a table or chart **and** one or two sentences of interpretation:

1. **Market structure:** how many listings per room type? What share are entire homes? Which neighbourhoods have the most listings?
2. **Prices:** median nightly price by room type, and the ten most expensive neighbourhoods **among those with at least 30 priced listings**. Also report the price per guest (`price / accommodates`).
3. **Professional hosts:** what share of listings belongs to hosts with 10 or more listings (`calculated_host_listings_count`)? How do their listings differ (room type, price, rating, availability)?
4. **Quality:** distribution of `review_scores_rating`; superhosts versus others.
5. **Activity:** what share of listings is active? How are availability and activity related?
6. **Amenities:** what are the 15 most common amenities? Compare median prices with and without air conditioning, and explain why this comparison alone does **not** prove that air conditioning raises prices.

### Task 4: Package (30 min)

- The command-line interface with `argparse`, as in Lesson 1.2.
- Tests for every parsing function in `cleaning.py` (parametrized, with edge cases such as missing values and `"Half-bath"`), and one end-to-end test on a small CSV built in a fixture.
- `ruff check`, `ruff format --check` and `mypy src tests` pass.
- A `README.md`: purpose, data source and license, how to download the data, how to run, a short summary of the main findings.

## 5. Self-Check Values (Bordeaux, Snapshot of 17 September 2026)

Use these to check your cleaning, not to replace your analysis. Small differences can come from different, justified decisions; large differences usually reveal a bug.

| Check | Value |
|---|---|
| Rows and columns of the raw file | 12,063 and 90 |
| Completely empty columns | 13 |
| Listings without a parseable price | about 36% |
| Share of listings with a price, among listings with zero availability over the next year | about 2% |
| Median price of entire homes / private rooms (priced listings) | about 124 and 60 |
| Share of listings whose host has 10 or more listings | about 8.5% |
| Median number of amenities per listing | 30 |
| Share of listings mentioning air conditioning | about 27% |

## 6. Grading Rubric (100 points)

| Area | Points | What earns full marks |
|---|---|---|
| Profiling and cleaning decisions | 25 | Problems identified from the data; every decision justified in the report; missing prices investigated, not just dropped |
| Correctness of cleaning code | 20 | Parsers handle all formats present; outliers flagged, not deleted; validation checks pass |
| Analysis | 25 | All six questions answered with appropriate tables or charts; minimum-size rules applied; interpretations are careful (no causal claims from correlations) |
| Charts | 10 | Right chart types, sorted, labeled, titles state findings, honest axes |
| Engineering quality | 15 | Project structure, pure functions, tests including edge cases, Ruff and mypy pass, one-command run |
| README | 5 | Another person can reproduce the report from scratch |

70 points or more passes. Record your score honestly in the progress tracker.

## 7. Stretch Goals

1. **Second city:** run the same command on another city and add a comparison section. If your code needed changes, note which assumptions broke.
2. **Map:** plot listings by latitude and longitude, colored by price quantile (a scatter plot is enough; no map library needed).
3. **Text encoding check:** some neighbourhood names in the Bordeaux snapshot lost their accented characters (`Saint-Aubin-de-Mdoc` instead of `Saint-Aubin-de-Médoc`). Detect names that look damaged and report them; explain why such problems appear when text passes through systems with different encodings.
4. **HTML report:** render `report.md` to HTML so non-technical readers can open it in a browser.
