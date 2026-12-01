"""Solutions to Exercise 1.6.1 (five business questions) and 1.6.2 (customer table)."""

from __future__ import annotations

import pandas as pd

from paths import DATA_DIR


def load_tickets() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "support_tickets.csv", parse_dates=["created_at"])


def best_agent(tickets: pd.DataFrame, min_tickets: int = 100) -> pd.Series:
    """(a) Agent with the lowest median first response, among agents with enough tickets."""
    stats = tickets.groupby("agent_id")["first_response_minutes"].agg(["count", "median"])
    eligible = stats[stats["count"] >= min_tickets].sort_values("median")
    return eligible.iloc[0]


def urgent_share_by_plan(tickets: pd.DataFrame) -> pd.Series:
    """(b) Share of tickets that are urgent, per plan."""
    return tickets.assign(urgent=tickets["priority"] == "urgent").groupby("plan")["urgent"].mean()


def slowest_slot(tickets: pd.DataFrame, min_tickets: int = 20) -> pd.Series:
    """(c) Weekday and hour with the slowest median first response (enough tickets only)."""
    slots = (
        tickets.assign(weekday=tickets["created_at"].dt.day_name(), hour=tickets["created_at"].dt.hour)
        .groupby(["weekday", "hour"])["first_response_minutes"]
        .agg(["count", "median"])
    )
    return slots[slots["count"] >= min_tickets].sort_values("median", ascending=False).iloc[0]


def billing_refunds_by_country(tickets: pd.DataFrame) -> pd.Series:
    """(d) Total refunds of billing tickets per country, largest first."""
    billing = tickets[tickets["category"] == "billing"]
    return billing.groupby("country")["refund_eur"].sum().sort_values(ascending=False)


def weekly_satisfaction_change(tickets: pd.DataFrame) -> pd.DataFrame:
    """(e) Mean satisfaction per complete week and its change from the previous week."""
    weekly = tickets.set_index("created_at").resample("W-SUN")["satisfaction"].agg(["mean", "count"])
    weekly = weekly[weekly.index <= tickets["created_at"].max()]  # complete weeks only
    return weekly.assign(change=weekly["mean"].diff()).round(3)


def customer_table(tickets: pd.DataFrame) -> pd.DataFrame:
    """Exercise 1.6.2: one row per customer, with a simple segment."""
    customers = tickets.groupby("customer_id").agg(
        tickets=("ticket_id", "count"),
        first_ticket=("created_at", "min"),
        last_ticket=("created_at", "max"),
        slow_share=("first_response_minutes", lambda s: (s > 60).mean()),
        mean_satisfaction=("satisfaction", "mean"),
    )
    segment = pd.cut(customers["tickets"], bins=[0, 2, 5, 1_000], labels=["occasional", "regular", "heavy"])
    return customers.assign(segment=segment)


if __name__ == "__main__":
    data = load_tickets()
    pd.set_option("display.width", 110)
    best = best_agent(data)
    print("(a)", best.name, best.to_dict())
    print("(b)", urgent_share_by_plan(data).round(3).to_dict())
    slot = slowest_slot(data)
    print("(c)", slot.name[0], f"{int(slot.name[1])}:00", slot.to_dict())
    print("(d)", billing_refunds_by_country(data).round(2).head(3).to_dict())
    print("(e)\n", weekly_satisfaction_change(data).head(4))
    table = customer_table(data)
    print(table["segment"].value_counts().to_dict())
    print(table.groupby("segment", observed=True)["mean_satisfaction"].mean().round(2).to_dict())
