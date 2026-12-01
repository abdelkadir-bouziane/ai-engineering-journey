"""Week 2 assignment, reference run. Usage: python run_comparison.py data/listings.csv.gz"""

from __future__ import annotations

import json
import sys

import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import KFold, cross_validate, train_test_split

from price_model import (
    LOG_RMSE,
    NUMERIC,
    PRICE_CAP,
    build_features,
    candidate_models,
    log_rmse,
    modeling_table,
)

pd.set_option("display.width", 120)
CV = KFold(n_splits=5, shuffle=True, random_state=0)


def main(path: str) -> None:
    raw = pd.read_csv(path)
    prices = build_features(raw)["price"]
    print(f"listings {len(raw)}, priced {prices.notna().sum()}, above {PRICE_CAP:.0f} EUR: "
          f"{(prices > PRICE_CAP).sum()}")
    table = modeling_table(raw)
    X, y = table.drop(columns=["price"]), table["price"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"modeling rows {len(table)}: train {len(X_train)}, test {len(X_test)}")

    print("== 5-fold cross-validation on the training set")
    scoring = {"mae": "neg_mean_absolute_error", "log_rmse": LOG_RMSE, "r2": "r2"}
    for name, model in candidate_models().items():
        r = cross_validate(model, X_train, y_train, cv=CV, scoring=scoring)
        print(f"{name:<18} MAE {-r['test_mae'].mean():5.1f} +/- {r['test_mae'].std():3.1f} EUR   "
              f"log RMSE {-r['test_log_rmse'].mean():.3f}   R2 {r['test_r2'].mean():.3f}   "
              f"fit {r['fit_time'].mean():.1f} s")

    print("== the same comparison without the 1,000-euro cap (ridge and boosting)")
    uncapped = build_features(raw).dropna(subset=["price"])
    X_all, y_all = uncapped.drop(columns=["price"]), uncapped["price"]
    X_all_train, _, y_all_train, _ = train_test_split(X_all, y_all, test_size=0.2, random_state=42)
    for name in ["ridge", "gradient boosting"]:
        r = cross_validate(candidate_models()[name], X_all_train, y_all_train, cv=CV,
                           scoring={"mae": "neg_mean_absolute_error", "r2": "r2"})
        print(f"{name:<18} MAE {-r['test_mae'].mean():5.1f} EUR   R2 {r['test_r2'].mean():.3f}")

    print("== final test, gradient boosting")
    model = candidate_models()["gradient boosting"].fit(X_train, y_train)
    predicted = pd.Series(model.predict(X_test), index=X_test.index)
    print(f"test MAE {mean_absolute_error(y_test, predicted):.1f} EUR, log RMSE "
          f"{log_rmse(y_test, predicted):.3f}, median price {y_test.median():.0f} EUR")

    errors = pd.DataFrame({"room_type": X_test["room_type"], "actual": y_test, "predicted": predicted,
                           "abs_error": (y_test - predicted).abs()})
    errors["price_band"] = pd.qcut(errors["actual"], 4, labels=["Q1 cheapest", "Q2", "Q3", "Q4 dearest"])
    print(errors.groupby("room_type", observed=True).agg(listings=("actual", "size"),
          median_price=("actual", "median"), mae=("abs_error", "mean")).round(1).to_string())
    print(errors.groupby("price_band", observed=True).agg(median_price=("actual", "median"),
          mean_predicted=("predicted", "mean"), mean_actual=("actual", "mean"),
          mae=("abs_error", "mean")).round(1).to_string())
    print(f"share of test listings within 25% of their price: "
          f"{((errors['abs_error'] / errors['actual']) <= 0.25).mean():.1%}")

    result = permutation_importance(model, X_test, y_test, scoring="neg_mean_absolute_error",
                                    n_repeats=10, random_state=0, n_jobs=-1)
    importance = pd.Series(result.importances_mean, index=X_test.columns).sort_values(ascending=False)
    print("permutation importance (MAE increase in EUR):")
    print(importance.head(6).round(1).to_string())

    print("== leakage, demonstrated (gradient boosting, 5-fold CV MAE)")
    for name, extra in [("estimated_revenue_l365d", ["estimated_revenue_l365d"]),
                        ("revenue + occupancy", ["estimated_revenue_l365d", "estimated_occupancy_l365d"]),
                        ("price_quote_price_per_night", ["price_quote_price_per_night"])]:
        leaky_model = candidate_models(numeric=[*NUMERIC, *extra])["gradient boosting"]
        r = cross_validate(leaky_model, X_train.join(raw.loc[X_train.index, extra]), y_train, cv=CV,
                           scoring={"mae": "neg_mean_absolute_error"})
        print(f"with {name:<28} CV MAE {-r['test_mae'].mean():5.1f} EUR")
    occupancy = raw.loc[table.index, "estimated_occupancy_l365d"]
    print(f"priced listings with zero estimated occupancy: {(occupancy == 0).mean():.1%}")

    monthly = raw.loc[table.index, "price_quote_raw"].map(
        lambda text: json.loads(text)["quote"].get("is_monthly_priced") if isinstance(text, str) else None)
    long_stay = table["minimum_nights"] >= 28
    print("== what does 'price' mean? quotes priced from a monthly rate")
    print(pd.DataFrame({"min_nights_28_plus": long_stay, "monthly_priced_quote": monthly,
                        "price": table["price"]}).groupby(["min_nights_28_plus", "monthly_priced_quote"])
          ["price"].agg(listings="size", median_price="median").round(1).to_string())
    print("listings with zero reviews in the modeling table:",
          f"{(raw.loc[table.index, 'number_of_reviews'] == 0).mean():.1%}")


if __name__ == "__main__":
    main(sys.argv[1])
