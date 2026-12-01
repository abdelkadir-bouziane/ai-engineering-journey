"""Tests for the assignment reference code. Run: pytest (with the Week 2 environment)."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from price_model import (
    CATEGORICAL,
    NUMERIC,
    amenity_features,
    build_features,
    log_rmse,
    parse_bathrooms,
    parse_price,
)


def test_parse_price() -> None:
    parsed = parse_price(pd.Series(["$1,250.00", "$75.81", None, ""]))
    assert parsed.iloc[:2].tolist() == [1250.0, 75.81]
    assert parsed.iloc[2:].isna().all()


def test_parse_bathrooms() -> None:
    parsed = parse_bathrooms(pd.Series(["1.5 baths", "1 shared bath", "Half-bath", "Shared half-bath", None]))
    assert parsed["bathrooms"].iloc[:4].tolist() == [1.5, 1.0, 0.5, 0.5]
    assert np.isnan(parsed["bathrooms"].iloc[4])
    assert parsed["shared_bath"].tolist() == [0, 1, 0, 1, 0]


def test_amenity_features() -> None:
    amenities = pd.Series([json.dumps(["Wifi", "Central air conditioning", "Free parking on premises"]),
                           json.dumps(["Dedicated workspace"]), None])
    features = amenity_features(amenities)
    assert features["amenity_count"].tolist() == [3, 1, 0]
    assert features["air_conditioning"].tolist() == [1, 0, 0]
    assert features["workspace"].tolist() == [0, 1, 0]
    assert features["parking"].tolist() == [1, 0, 0]


def test_build_features_excludes_leaking_and_unknown_columns() -> None:
    raw = pd.DataFrame({
        "price": ["$100.00"], "room_type": ["Private room"], "neighbourhood_cleansed": ["Centre ville"],
        "property_type": ["Private room in rental unit"], "accommodates": [2], "bedrooms": [1.0],
        "beds": [1.0], "latitude": [44.84], "longitude": [-0.57], "minimum_nights": [2],
        "calculated_host_listings_count": [1], "host_is_superhost": ["t"], "hosts_time_as_host_years": [3],
        "bathrooms_text": ["1 shared bath"], "amenities": ['["Wifi"]'],
        "price_quote_price_per_night": [100.0], "estimated_revenue_l365d": [3000.0], "number_of_reviews": [12],
    })
    features = build_features(raw)
    assert list(features.columns) == ["price", *CATEGORICAL, *NUMERIC]
    assert features.loc[0, "price"] == 100.0 and features.loc[0, "superhost"] == 1


def test_log_rmse() -> None:
    assert log_rmse(np.array([100.0, 100.0]), np.array([100.0, 100.0])) == 0.0
    assert log_rmse(np.array([100.0]), np.array([100.0 * np.e])) == pytest.approx(1.0)
