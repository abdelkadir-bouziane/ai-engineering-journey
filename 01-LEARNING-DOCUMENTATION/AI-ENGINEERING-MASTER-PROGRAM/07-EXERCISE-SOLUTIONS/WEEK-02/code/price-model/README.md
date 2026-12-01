# price-model (reference code)

Reference code of the Week 2 assignment: which model prices an Inside Airbnb listing best? The explanations and results are in [assignment-reference.md](../../assignment-reference.md).

```bash
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" pytest
uv run --project "../../../../01-PHASE-1-AI-FOUNDATIONS/WEEK-02-MACHINE-LEARNING/code" python run_comparison.py path/to/listings.csv.gz
```

| File | Content |
|---|---|
| `price_model.py` | Parsing (price, bathrooms, amenities), the feature table, the excluded columns and why, the four candidate pipelines, the log-RMSE scorer |
| `run_comparison.py` | Every number of the reference notes: comparison, test, error analysis, permutation importance, leakage demonstrations (about 30 seconds) |
| `tests/test_price_model.py` | 5 unit tests on hand-made data |

Data: Inside Airbnb, Bordeaux, snapshot of 17 September 2026 (`price_model.URL`), CC BY 4.0. Download it as in the Week 1 assignment; it is not part of this repository.
