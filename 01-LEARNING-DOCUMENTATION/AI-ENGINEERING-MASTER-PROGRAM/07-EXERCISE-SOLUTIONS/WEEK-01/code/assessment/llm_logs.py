"""Reference solution of the Week 1 assessment, Part C."""

from __future__ import annotations

from io import StringIO

import pandas as pd
from pydantic import BaseModel, Field

RAW = """request_id,timestamp,model,latency_ms,input_tokens,output_tokens,cost,feedback
r-001,2026-11-02 09:00:01,small-model,820,512,128,$0.0004,up
r-002,2026-11-02 09:00:05,Small-Model ,1340,640,256,$0.0006,
r-003,2026/11/02 09:01:10,large-model,2950,512,300,$0.0081,up
r-004,2026-11-02 09:02:00,LARGE-MODEL,timeout,700,0,$0.0000,down
r-005,2026-11-02 09:02:30,small-model,-5,300,90,$0.0002,up
r-006,2026-11-02 09:03:00,large-model,3410,900,410,$0.0120,down
r-007,2026-11-02 09:03:45,small-model,950,450,150,$0.0004,DOWN
r-008,2026/11/02 09:04:12,small-model,1100,610,200,$0.0005,up
r-008,2026/11/02 09:04:12,small-model,1100,610,200,$0.0005,up
r-009,2026-11-02 09:05:00,large-model,2600,480,260,$0.0068,
r-010,not logged,small-model,780,390,120,$0.0003,up
r-011,2026-11-02 09:06:30,large-model,4100,1200,520,$0.0155,up
r-012,2026-11-02 09:07:00,small-model,1020,520,180,$0.0005,n/a
"""


class ModelSummary(BaseModel):
    model: str
    requests: int = Field(ge=0)
    timeouts: int = Field(ge=0)
    p50_latency_ms: float | None
    p95_latency_ms: float | None
    total_cost_usd: float = Field(ge=0)
    total_tokens: int = Field(ge=0)
    thumbs_up_rate: float | None = Field(default=None, ge=0, le=1)


def load(raw: str = RAW) -> pd.DataFrame:
    return pd.read_csv(
        StringIO(raw), dtype={"latency_ms": "string", "feedback": "string"}
    )


def clean(df: pd.DataFrame) -> pd.DataFrame:
    deduplicated = df.drop_duplicates(subset="request_id", keep="first")
    latency_text = deduplicated["latency_ms"].str.strip().str.lower()
    latency = pd.to_numeric(latency_text, errors="coerce")
    feedback = deduplicated["feedback"].str.strip().str.lower()
    return deduplicated.assign(
        model=deduplicated["model"].str.strip().str.lower().astype("category"),
        timestamp=pd.to_datetime(
            deduplicated["timestamp"], format="mixed", errors="coerce"
        ),
        timed_out=latency_text == "timeout",
        latency_ms=latency.mask(latency < 0),
        cost_usd=pd.to_numeric(deduplicated["cost"].str.replace("$", "", regex=False)),
        feedback=feedback.where(feedback.isin(["up", "down"])),
    ).drop(columns="cost")


def summarize(df: pd.DataFrame) -> list[ModelSummary]:
    summaries = []
    for model, group in df.groupby("model", observed=True):
        latency = group["latency_ms"].dropna()
        rated = group["feedback"].dropna()
        summaries.append(
            ModelSummary(
                model=str(model),
                requests=len(group),
                timeouts=int(group["timed_out"].sum()),
                p50_latency_ms=float(latency.quantile(0.5))
                if not latency.empty
                else None,
                p95_latency_ms=float(latency.quantile(0.95))
                if not latency.empty
                else None,
                total_cost_usd=round(float(group["cost_usd"].sum()), 4),
                total_tokens=int(
                    (group["input_tokens"] + group["output_tokens"]).sum()
                ),
                thumbs_up_rate=float((rated == "up").mean())
                if not rated.empty
                else None,
            )
        )
    return summaries


if __name__ == "__main__":
    cleaned = clean(load())
    print(
        len(cleaned),
        "requests;",
        int(cleaned["timestamp"].isna().sum()),
        "unparseable timestamp;",
        int(cleaned["latency_ms"].isna().sum()),
        "missing latencies",
    )
    for summary in summarize(cleaned):
        print(summary.model_dump())
