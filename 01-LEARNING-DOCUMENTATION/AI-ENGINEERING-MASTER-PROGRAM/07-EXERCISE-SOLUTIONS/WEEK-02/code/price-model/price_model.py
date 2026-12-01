"""Week 2 assignment, reference code: features, pipelines and metrics for the price model.

Data: Inside Airbnb, Bordeaux, snapshot of 17 September 2026 (CC BY 4.0).
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import RidgeCV
from sklearn.metrics import make_scorer, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

URL = ("https://data.insideairbnb.com/france/nouvelle-aquitaine/bordeaux/2026-09-17/"
       "data/listings.csv.gz")
# Columns computed from the price itself: never features.
LEAKY = ["price_quote_price_per_night", "price_quote_total_price", "price_quote_raw",
         "estimated_revenue_l365d"]
# Columns that do not exist yet for a listing that is about to be published.
NOT_YET_KNOWN = ["number_of_reviews", "review_scores_rating", "reviews_per_month",
                 "estimated_occupancy_l365d", "availability_365"]
CATEGORICAL = ["room_type", "neighbourhood", "property_type"]
NUMERIC = ["accommodates", "bedrooms", "beds", "bathrooms", "shared_bath", "latitude", "longitude",
           "minimum_nights", "host_listings", "superhost", "host_years", "amenity_count",
           "air_conditioning", "workspace", "parking"]
PRICE_CAP = 1000.0  # euros per night; above it, listings are excluded (0.3%, see the report)


def parse_price(series: pd.Series) -> pd.Series:
    text = series.astype("string").str.replace(r"[$,]", "", regex=True).str.strip()
    return pd.Series(pd.to_numeric(text.mask(text == ""), errors="coerce"), index=series.index,
                     dtype="float64")


def parse_bathrooms(text: pd.Series) -> pd.DataFrame:
    lower = text.astype("string").str.lower()
    number = pd.to_numeric(lower.str.extract(r"(\d+(?:\.\d+)?)")[0], errors="coerce")
    number = number.mask(number.isna() & lower.str.contains("half", na=False), 0.5)
    return pd.DataFrame({"bathrooms": number.astype("float64"),
                         "shared_bath": lower.str.contains("shared", na=False).astype(int)})


def amenity_features(amenities: pd.Series) -> pd.DataFrame:
    lists = amenities.fillna("[]").map(json.loads).map(lambda items: [i.lower() for i in items])

    def has(keyword: str) -> pd.Series:
        return lists.map(lambda items: any(keyword in item for item in items)).astype(int)

    return pd.DataFrame({"amenity_count": lists.map(len), "air_conditioning": has("air conditioning"),
                         "workspace": has("workspace"), "parking": has("parking")})


def build_features(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per listing: the target `price` and the features known before publication."""
    features = pd.DataFrame({
        "price": parse_price(raw["price"]),
        "room_type": raw["room_type"],
        "neighbourhood": raw["neighbourhood_cleansed"],
        "property_type": raw["property_type"],
        "accommodates": raw["accommodates"],
        "bedrooms": raw["bedrooms"],
        "beds": raw["beds"],
        "latitude": raw["latitude"],
        "longitude": raw["longitude"],
        "minimum_nights": raw["minimum_nights"],
        "host_listings": raw["calculated_host_listings_count"],
        "superhost": (raw["host_is_superhost"] == "t").astype(int),
        "host_years": raw["hosts_time_as_host_years"],
    }, index=raw.index)
    return pd.concat([features, parse_bathrooms(raw["bathrooms_text"]),
                      amenity_features(raw["amenities"])], axis=1)[["price", *CATEGORICAL, *NUMERIC]]


def modeling_table(raw: pd.DataFrame) -> pd.DataFrame:
    """Priced listings at or below the cap."""
    features = build_features(raw)
    return features[features["price"].notna() & (features["price"] <= PRICE_CAP)]


def preprocessing(scale: bool, numeric: list[str] = NUMERIC) -> ColumnTransformer:
    numeric_steps = make_pipeline(SimpleImputer(strategy="median", add_indicator=True),
                                  StandardScaler() if scale else "passthrough")
    categorical = OneHotEncoder(handle_unknown="ignore", min_frequency=20, sparse_output=False)
    return ColumnTransformer([("numeric", numeric_steps, list(numeric)),
                              ("categorical", categorical, CATEGORICAL)])


def on_log_scale(model) -> TransformedTargetRegressor:
    """Train on log(price), predict in euros."""
    return TransformedTargetRegressor(regressor=model, func=np.log, inverse_func=np.exp)


def candidate_models(numeric: list[str] = NUMERIC) -> dict[str, TransformedTargetRegressor]:
    return {
        "median baseline": on_log_scale(DummyRegressor(strategy="median")),
        "ridge": on_log_scale(make_pipeline(preprocessing(True, numeric),
                                            RidgeCV(alphas=np.logspace(-2, 3, 11)))),
        "random forest": on_log_scale(make_pipeline(preprocessing(False, numeric), RandomForestRegressor(
            n_estimators=300, min_samples_leaf=3, n_jobs=-1, random_state=0))),
        "gradient boosting": on_log_scale(make_pipeline(
            preprocessing(False, numeric),
            HistGradientBoostingRegressor(learning_rate=0.05, max_iter=1000, early_stopping=True,
                                          random_state=0))),
    }


def log_rmse(y_true, y_pred) -> float:
    """RMSE of the logarithms: about the typical relative error (0.30 is roughly 30%)."""
    return root_mean_squared_error(np.log(y_true), np.log(y_pred))


LOG_RMSE = make_scorer(log_rmse, greater_is_better=False)
