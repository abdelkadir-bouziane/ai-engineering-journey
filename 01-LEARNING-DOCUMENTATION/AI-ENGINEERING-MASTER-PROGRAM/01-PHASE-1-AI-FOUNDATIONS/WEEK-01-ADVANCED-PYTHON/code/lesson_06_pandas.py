"""Runnable code of 06-pandas-data-manipulation.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_06_pandas.py
"""

import warnings

import pandas as pd

pd.set_option("display.width", 110)
pd.set_option("display.max_columns", 12)

tickets = pd.read_csv("data/support_tickets.csv", parse_dates=["created_at"])
print(tickets.shape)
print(tickets.dtypes)
print(tickets[["ticket_id", "created_at", "channel", "priority", "first_response_minutes"]].head(3))
print(tickets[["first_response_minutes", "resolution_hours", "satisfaction"]].describe().round(1))

def memory_mb(df: pd.DataFrame) -> float:
    return df.memory_usage(deep=True).sum() / 1_000_000


before = memory_mb(tickets)
low_cardinality = ["plan", "country", "channel", "category", "priority", "status", "agent_id"]
tickets = tickets.astype({column: "category" for column in low_cardinality})
tickets["priority"] = tickets["priority"].cat.set_categories(
    ["low", "medium", "high", "urgent"], ordered=True
)
print(f"memory: {before:.2f} MB -> {memory_mb(tickets):.2f} MB")
print(tickets["priority"].cat.categories.tolist(), "| tickets above medium:", (tickets["priority"] > "medium").sum())
print(tickets["satisfaction"].astype("Int64").head(5).tolist())

urgent_email = tickets.loc[
    (tickets["priority"] == "urgent") & (tickets["channel"] == "email"),
    ["ticket_id", "category", "first_response_minutes"],
]
print(len(urgent_email), "urgent email tickets")
print(urgent_email.head(3))

slow_paid = tickets.query("first_response_minutes > 120 and plan in ['pro', 'enterprise']")
print(len(slow_paid), "slow tickets from paying customers")

january = tickets[tickets["created_at"].between("2026-01-05", "2026-01-31 23:59")]
print(len(january), "tickets in January")

enriched = tickets.assign(
    week=tickets["created_at"].dt.to_period("W").dt.start_time,
    hour=tickets["created_at"].dt.hour,
    weekday=tickets["created_at"].dt.day_name(),
    is_slow=tickets["first_response_minutes"] > 60,
    first_response_hours=(tickets["first_response_minutes"] / 60).round(2),
    mentions_refund=tickets["subject"].str.lower().str.contains("refund"),
)
print(enriched[["ticket_id", "week", "hour", "weekday", "is_slow", "mentions_refund"]].head(4))
print("share of slow first responses:", round(enriched["is_slow"].mean(), 3))

by_category = (
    tickets.groupby("category", observed=True)
    .agg(
        tickets=("ticket_id", "count"),
        median_first_response=("first_response_minutes", "median"),
        p90_first_response=("first_response_minutes", lambda s: s.quantile(0.9)),
        satisfaction=("satisfaction", "mean"),
        rated_share=("satisfaction", lambda s: s.notna().mean()),
    )
    .round(2)
    .sort_values("tickets", ascending=False)
)
print(by_category)

print(tickets.groupby(["channel", "priority"], observed=True)["first_response_minutes"].median().unstack().round(1))
print(tickets["status"].value_counts(normalize=True).round(3))

agents = pd.read_csv("data/agents.csv")
with_team = tickets.merge(agents, on="agent_id", how="left", validate="many_to_one")
print(with_team.shape, "| missing teams:", with_team["team"].isna().sum())
print(with_team.groupby("team")["first_response_minutes"].median().round(1))

# A corrupted lookup table: agent A01 appears twice.
agents_dup = pd.concat([agents, agents[agents["agent_id"] == "A01"]])
exploded = tickets.merge(agents_dup, on="agent_id", how="left")
print("rows before:", len(tickets), "after a join on a duplicated key:", len(exploded))
try:
    tickets.merge(agents_dup, on="agent_id", how="left", validate="many_to_one")
except pd.errors.MergeError as error:
    print("validate caught it:", str(error).splitlines()[0])

wide = tickets.pivot_table(
    index="category", columns="priority", values="resolution_hours",
    aggfunc="median", observed=True,
).round(1)
print(wide)

long = wide.reset_index().melt(id_vars="category", var_name="priority", value_name="median_hours")
print(long.head(4))
print(long.shape)

weekly = (
    tickets.set_index("created_at")
    .resample("W-SUN")
    .agg(tickets=("ticket_id", "count"), median_first_response=("first_response_minutes", "median"))
)
weekly["tickets_4w_avg"] = weekly["tickets"].rolling(window=4, min_periods=1).mean().round(1)
weekly["change_vs_last_week"] = weekly["tickets"].diff()
print(weekly.head(6).round(1))

demo = tickets[["ticket_id", "first_response_minutes"]].head(3).copy()

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    demo["first_response_minutes"][demo["first_response_minutes"] > 10] = 0  # chained assignment
print("after chained assignment:", demo["first_response_minutes"].tolist())
print("warning raised:", [w.category.__name__ for w in caught])

demo.loc[demo["first_response_minutes"] > 10, "first_response_minutes"] = 0  # correct form
print("after loc assignment:     ", demo["first_response_minutes"].tolist())

subset = demo[demo["first_response_minutes"] == 0]
subset.loc[:, "ticket_id"] = "CHANGED"
print("parent unchanged by subset edit:", demo["ticket_id"].tolist())

values = demo["first_response_minutes"].to_numpy()
print("array from to_numpy() is writeable:", values.flags.writeable)

from pathlib import Path


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(
        is_slow=df["first_response_minutes"] > 60,
        weekday=df["created_at"].dt.day_name(),
    )


def resolved_only(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "resolved"]


report = (
    tickets
    .pipe(resolved_only)
    .pipe(add_features)
    .groupby("weekday", observed=True)
    .agg(tickets=("ticket_id", "count"), slow_share=("is_slow", "mean"), satisfaction=("satisfaction", "mean"))
    .reindex(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    .round(2)
)
print(report)

Path("output").mkdir(exist_ok=True)
tickets.to_parquet("output/tickets.parquet", index=False)
reloaded = pd.read_parquet("output/tickets.parquet")
print("dtypes preserved:", reloaded["priority"].dtype, reloaded["created_at"].dtype)
print(f"csv: {Path('data/support_tickets.csv').stat().st_size / 1000:.0f} kB, parquet: {Path('output/tickets.parquet').stat().st_size / 1000:.0f} kB")
