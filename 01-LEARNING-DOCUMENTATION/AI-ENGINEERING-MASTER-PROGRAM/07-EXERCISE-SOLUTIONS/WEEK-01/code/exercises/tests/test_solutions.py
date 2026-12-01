"""Tests for the Week 1 exercise solutions. Run from this folder: uv run pytest"""

from __future__ import annotations

import asyncio
import logging
import time

import numpy as np
import pandas as pd
import pytest
from pydantic import ValidationError

import cleaning
import ex_1_3
import ex_1_4
import ex_1_5
import ex_1_6
from paths import DATA_DIR


# 1.3 -------------------------------------------------------------------------
def test_timed_logs_and_keeps_metadata(caplog: pytest.LogCaptureFixture) -> None:
    @ex_1_3.timed
    def add(a: int, b: int) -> int:
        """Add two numbers."""
        return a + b

    with caplog.at_level(logging.DEBUG):
        assert add(2, 3) == 5
    assert add.__name__ == "add" and add.__doc__ == "Add two numbers."
    assert "took" in caplog.text


def test_classify_many_respects_concurrency_and_order() -> None:
    client = ex_1_3.FakeAsyncClient(latency=0.05)
    texts = [f"refund {i}" if i % 2 else f"login {i}" for i in range(10)]
    start = time.perf_counter()
    results = asyncio.run(ex_1_3.classify_many(texts, client, max_concurrency=5))
    elapsed = time.perf_counter() - start
    assert results == ["other", "billing"] * 5
    assert client.max_in_flight == 5
    assert 0.09 < elapsed < 0.3  # two waves of 0.05 s


@pytest.mark.parametrize(
    ("size", "overlap", "expected"),
    [
        (4, 1, [[0, 1, 2, 3], [3, 4, 5, 6], [6, 7, 8, 9]]),
        (5, 0, [[0, 1, 2, 3, 4], [5, 6, 7, 8, 9]]),
        (6, 2, [[0, 1, 2, 3, 4, 5], [4, 5, 6, 7, 8, 9]]),
        (20, 5, [list(range(10))]),
    ],
)
def test_sliding_windows(size: int, overlap: int, expected: list[list[int]]) -> None:
    assert list(ex_1_3.sliding_windows(list(range(10)), size, overlap)) == expected


def test_sliding_windows_invalid_overlap() -> None:
    with pytest.raises(ValueError):
        list(ex_1_3.sliding_windows([1, 2, 3], size=2, overlap=2))


# 1.4 -------------------------------------------------------------------------
GOOD_REFUND = {"ticket_id": "T-12", "amount": 49.9, "currency": "EUR", "reason": "Charged twice for March"}


def test_refund_valid() -> None:
    assert ex_1_4.RefundRequest.model_validate(GOOD_REFUND).amount == 49.9


@pytest.mark.parametrize(
    "changes",
    [
        {"amount": 0},
        {"amount": 20_000, "manager_approved": True},
        {"currency": "GBP"},
        {"reason": "too short"},
        {"ticket_id": "12"},
        {"amount": 900},
    ],
)
def test_refund_invalid(changes: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        ex_1_4.RefundRequest.model_validate(GOOD_REFUND | changes)


def test_large_refund_with_approval_is_valid() -> None:
    ex_1_4.RefundRequest.model_validate(GOOD_REFUND | {"amount": 900, "manager_approved": True})


def test_check_replies() -> None:
    replies = [
        (
            '{"category": "billing", "priority": "high", "summary": "Double charge.", '
            '"needs_human": false, "language": "en", "confidence": 0.92}'
        ),
        (
            '{"category": "billing", "priority": "high", "summary": "Double charge.", '
            '"needs_human": false, "language": "English", "confidence": 1.4}'
        ),
        '{"category": "refunds", "priority": "high", "summary": "x", "needs_human": true}',
    ]
    assert ex_1_4.check_replies(replies) == [
        "valid",
        "invalid: confidence, language",
        "invalid: category, confidence, language",
    ]


def test_nested_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENVIRONMENT", "prod")
    monkeypatch.setenv("APP_LLM__MODEL", "bigger-model")
    monkeypatch.setenv("APP_LLM__TEMPERATURE", "0.2")
    settings = ex_1_4.AppSettings()
    assert (settings.environment, settings.llm.model, settings.llm.temperature) == ("prod", "bigger-model", 0.2)


# 1.5 -------------------------------------------------------------------------
def test_top_k_matches_brute_force() -> None:
    rng = np.random.default_rng(0)
    queries, docs = rng.normal(size=(7, 16)), rng.normal(size=(50, 16))
    indices, scores = ex_1_5.top_k_similar(queries, docs, k=5)
    for qi, query in enumerate(queries):
        sims = [float(query @ d / (np.linalg.norm(query) * np.linalg.norm(d))) for d in docs]
        expected = sorted(range(len(docs)), key=lambda j: -sims[j])[:5]
        assert indices[qi].tolist() == expected
        assert np.allclose(scores[qi], [sims[j] for j in expected])


def test_scaling_handles_constant_columns() -> None:
    x = np.array([[1.0, 5.0], [3.0, 5.0], [5.0, 5.0]])
    assert np.allclose(ex_1_5.min_max_scale(x), [[0, 0], [0.5, 0], [1, 0]])
    standardized = ex_1_5.standardize(x)
    assert np.allclose(standardized.mean(axis=0), 0) and np.allclose(standardized[:, 1], 0)


def test_one_hot_and_confusion_matrix() -> None:
    labels = np.array([0, 2, 1, 2])
    assert ex_1_5.one_hot(labels, 3).tolist() == [[1, 0, 0], [0, 0, 1], [0, 1, 0], [0, 0, 1]]
    matrix = ex_1_5.confusion_matrix(np.array([0, 1, 1, 2]), np.array([0, 1, 2, 2]), 3)
    assert matrix.tolist() == [[1, 0, 0], [0, 1, 1], [0, 0, 1]]


# 1.6 -------------------------------------------------------------------------
def test_business_questions_run_on_real_data() -> None:
    tickets = ex_1_6.load_tickets()
    assert ex_1_6.best_agent(tickets)["count"] >= 100
    shares = ex_1_6.urgent_share_by_plan(tickets)
    assert set(shares.index) == {"free", "pro", "enterprise"} and shares.between(0, 1).all()
    assert ex_1_6.billing_refunds_by_country(tickets).is_monotonic_decreasing
    weekly = ex_1_6.weekly_satisfaction_change(tickets)
    assert weekly["count"].min() > 50  # the incomplete last week was removed
    assert ex_1_6.customer_table(tickets)["tickets"].sum() == len(tickets)


# 1.7 -------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("text", "expected"),
    [("€1,234.50", 1234.5), ("31.50 EUR", 31.5), ("", None)],
)
def test_parse_money(text: str, expected: float | None) -> None:
    value = cleaning.parse_money(pd.Series([text], dtype="string")).iloc[0]
    assert (pd.isna(value) and expected is None) or value == expected


def test_normalize_channel_rejects_unknown_values() -> None:
    with pytest.raises(ValueError, match="sms"):
        cleaning.normalize_channel(pd.Series(["email", "SMS "]))


def test_to_snake_case() -> None:
    assert cleaning.to_snake_case("First Response (min)") == "first_response_min"


def test_clean_tickets_on_raw_export() -> None:
    cleaned = cleaning.clean_tickets(pd.read_csv(DATA_DIR / "support_tickets_raw.csv"))
    assert len(cleaned) == 2000 and cleaned["ticket_id"].is_unique
    assert set(cleaned["channel"].cat.categories) == set(cleaning.CHANNELS)


def test_new_export_with_sms_and_day_first_dates() -> None:
    """Exercise 1.7.2: a new export with a new channel and day-first dates."""
    raw = pd.read_csv(DATA_DIR / "support_tickets_raw.csv").head(200).copy()
    raw.loc[0:9, "Channel "] = "SMS"
    raw.loc[10:19, "Created At"] = "05/02/2026 09:00"  # 5 February, day first
    raw.loc[20:24, "Satisfaction (1-5)"] = "N/A"
    with pytest.raises(ValueError, match="sms"):
        cleaning.clean_tickets(raw)  # the safe default: fail on the unknown channel
    cleaned = cleaning.clean_tickets(
        raw,
        channels=cleaning.CHANNELS | {"sms"},
        date_formats=["%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M", "%d/%m/%Y %H:%M"],
    )
    assert (cleaned["channel"] == "sms").sum() == 10
    assert (cleaned["created_at"] == pd.Timestamp("2026-02-05 09:00")).sum() == 10
