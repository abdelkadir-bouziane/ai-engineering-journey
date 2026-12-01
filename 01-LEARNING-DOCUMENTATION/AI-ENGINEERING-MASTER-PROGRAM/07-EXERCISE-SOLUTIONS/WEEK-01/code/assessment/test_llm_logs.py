import pandas as pd
import pytest

from llm_logs import ModelSummary, clean, load, summarize


@pytest.fixture
def cleaned() -> pd.DataFrame:
    return clean(load())


def test_duplicates_removed(cleaned: pd.DataFrame) -> None:
    assert len(cleaned) == 12 and cleaned["request_id"].is_unique


def test_models_normalized(cleaned: pd.DataFrame) -> None:
    assert set(cleaned["model"].cat.categories) == {"small-model", "large-model"}


def test_timeout_and_negative_latency(cleaned: pd.DataFrame) -> None:
    row4 = cleaned.set_index("request_id").loc["r-004"]
    row5 = cleaned.set_index("request_id").loc["r-005"]
    assert row4["timed_out"] and pd.isna(row4["latency_ms"])
    assert not row5["timed_out"] and pd.isna(row5["latency_ms"])


def test_feedback_values(cleaned: pd.DataFrame) -> None:
    assert cleaned["feedback"].value_counts().to_dict() == {"up": 6, "down": 3}


def test_summary_large_model(cleaned: pd.DataFrame) -> None:
    large = next(s for s in summarize(cleaned) if s.model == "large-model")
    assert (large.requests, large.timeouts, large.total_tokens) == (5, 1, 5282)
    assert large.p50_latency_ms == pytest.approx(3180.0)
    assert large.total_cost_usd == pytest.approx(0.0424)
    assert large.thumbs_up_rate == pytest.approx(0.5)


def test_summary_model_validates() -> None:
    with pytest.raises(ValueError):
        ModelSummary(
            model="x",
            requests=-1,
            timeouts=0,
            p50_latency_ms=None,
            p95_latency_ms=None,
            total_cost_usd=0,
            total_tokens=0,
        )
