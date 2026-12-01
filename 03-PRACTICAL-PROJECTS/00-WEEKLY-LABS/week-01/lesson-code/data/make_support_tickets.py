"""Generate the synthetic support-ticket datasets used in Week 1.

Three files are written next to this script:

* ``support_tickets.csv``      clean data (the "ground truth"), used in Lessons 1.6 and 1.8
* ``support_tickets_raw.csv``  the same tickets with realistic data-quality problems,
                               used in Lesson 1.7 and the exercises
* ``agents.csv``               a small lookup table of support agents, used for joins

The data is fictional but statistically realistic: response and resolution times are
skewed, satisfaction depends on speed, and missing values follow patterns.
Generation is deterministic (fixed seed), so everyone gets the same files.

Run from the ``code`` folder:  uv run python data/make_support_tickets.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_TICKETS = 2_000
OUT_DIR = Path(__file__).resolve().parent

CHANNELS = ["email", "chat", "phone", "web_form"]
CATEGORIES = ["billing", "technical", "account", "shipping", "other"]
PRIORITIES = ["low", "medium", "high", "urgent"]
PLANS = ["free", "pro", "enterprise"]
COUNTRIES = ["FR", "DE", "US", "GB", "ES", "MA", "NL", "IT"]
SUBJECTS = {
    "billing": ["Refund for double charge", "Invoice is wrong", "Cannot update credit card"],
    "technical": ["App crashes on startup", "Export to CSV fails", "API returns error 500"],
    "account": ["Cannot log in to my account", "Reset two-factor authentication", "Change account email"],
    "shipping": ["Package not delivered", "Wrong item received", "Change delivery address"],
    "other": ["Question about features", "Partnership request", "Feedback on new design"],
}


def make_clean(rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    agents = pd.DataFrame(
        {
            "agent_id": [f"A{i:02d}" for i in range(1, 13)],
            "team": ["tier1"] * 6 + ["tier2"] * 4 + ["billing_specialists"] * 2,
            "seniority_years": [1, 2, 1, 3, 2, 1, 5, 4, 6, 3, 4, 7],
        }
    )

    category = rng.choice(CATEGORIES, N_TICKETS, p=[0.25, 0.35, 0.2, 0.12, 0.08])
    priority = rng.choice(PRIORITIES, N_TICKETS, p=[0.35, 0.4, 0.2, 0.05])
    channel = rng.choice(CHANNELS, N_TICKETS, p=[0.4, 0.3, 0.15, 0.15])
    plan = rng.choice(PLANS, N_TICKETS, p=[0.5, 0.35, 0.15])

    start = pd.Timestamp("2026-01-05 08:00")
    minutes = np.sort(rng.integers(0, 60 * 24 * 7 * 12, N_TICKETS))  # 12 weeks of tickets
    created_at = start + pd.to_timedelta(minutes, unit="min")

    speed = {"low": 1.6, "medium": 1.2, "high": 0.8, "urgent": 0.5}
    factor = np.array([speed[p] for p in priority])
    first_response = np.round(rng.lognormal(mean=3.2, sigma=0.8, size=N_TICKETS) * factor, 1)
    resolution = np.round(rng.lognormal(mean=2.3, sigma=0.9, size=N_TICKETS) * factor, 1)

    status = rng.choice(["resolved", "open", "pending"], N_TICKETS, p=[0.82, 0.1, 0.08])
    resolution = np.where(status == "resolved", resolution, np.nan)

    # Satisfaction is better when the first response is fast; only resolved tickets get a score,
    # and unhappy customers answer the survey less often (missing not at random).
    base = 4.9 - 0.02 * first_response + rng.normal(0, 0.9, N_TICKETS)
    satisfaction = np.clip(np.round(base), 1, 5)
    answered = rng.random(N_TICKETS) < np.where(satisfaction <= 2, 0.35, 0.7)
    satisfaction = np.where((status == "resolved") & answered, satisfaction, np.nan)

    refund = np.where(
        (category == "billing") & (rng.random(N_TICKETS) < 0.4),
        np.round(rng.lognormal(3.5, 1.0, N_TICKETS), 2),
        np.nan,
    )
    agent_id = np.where(
        category == "billing",
        rng.choice(["A11", "A12", "A01", "A02"], N_TICKETS),
        rng.choice(agents["agent_id"].tolist()[:10], N_TICKETS),
    )
    subject = [str(rng.choice(SUBJECTS[c])) for c in category]

    tickets = pd.DataFrame(
        {
            "ticket_id": [f"T-{10001 + i}" for i in range(N_TICKETS)],
            "created_at": created_at,
            "customer_id": [f"C-{n}" for n in rng.integers(1000, 1700, N_TICKETS)],
            "plan": plan,
            "country": rng.choice(COUNTRIES, N_TICKETS, p=[0.3, 0.15, 0.15, 0.1, 0.1, 0.08, 0.07, 0.05]),
            "channel": channel,
            "category": category,
            "priority": priority,
            "subject": subject,
            "agent_id": agent_id,
            "status": status,
            "first_response_minutes": first_response,
            "resolution_hours": resolution,
            "satisfaction": satisfaction,
            "refund_eur": refund,
        }
    )
    return tickets, agents


def make_raw(clean: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    """Corrupt the clean data the way real exports are corrupted."""
    raw = clean.copy()
    n = len(raw)

    def pick(fraction: float) -> np.ndarray:
        return rng.random(n) < fraction

    # Dates as text, in two formats, with a few unparseable placeholders.
    text_dates = raw["created_at"].dt.strftime("%Y-%m-%d %H:%M:%S")
    alt = raw["created_at"].dt.strftime("%Y/%m/%d %H:%M")
    dates = np.where(pick(0.2), alt, text_dates)
    dates = np.where(pick(0.01), "not available", dates)
    raw["created_at"] = dates

    # Inconsistent spelling of categorical values.
    channel_variants = {"email": ["Email", "email ", "E-mail", "EMAIL"], "chat": ["Chat", "CHAT", " chat"],
                        "phone": ["Phone", "phone call"], "web_form": ["Web Form", "web-form", "webform"]}
    channels = raw["channel"].to_numpy(dtype=object, copy=True)
    for i in np.flatnonzero(pick(0.3)):
        channels[i] = rng.choice(channel_variants[channels[i]])
    raw["channel"] = channels

    priorities = raw["priority"].to_numpy(dtype=object, copy=True)
    for i in np.flatnonzero(pick(0.1)):
        priorities[i] = str(priorities[i]).upper()
    priorities[pick(0.02)] = None
    raw["priority"] = priorities

    raw["country"] = np.where(pick(0.1), raw["country"].str.lower(), raw["country"])
    categories = raw["category"].to_numpy(dtype=object, copy=True)
    categories[pick(0.04)] = None
    raw["category"] = categories
    raw["subject"] = np.where(pick(0.15), "  " + raw["subject"].str.upper() + " ", raw["subject"])

    # Numeric problems: data-entry errors, extreme values, placeholders.
    first = raw["first_response_minutes"].to_numpy(dtype=float, copy=True)
    first[pick(0.01)] *= -1
    first[pick(0.005)] = 99999.0
    first[pick(0.03)] = np.nan
    raw["first_response_minutes"] = first

    sat = raw["satisfaction"].astype(object)
    sat = sat.where(sat.isna(), sat.map(lambda v: str(int(v)) if v == v else v))
    sat[pick(0.08) & sat.isna()] = "not rated"
    sat[pick(0.005)] = "9"
    raw["satisfaction"] = sat

    def money(v: float) -> str:
        if v != v:  # NaN
            return ""
        return f"€{v:,.2f}" if rng.random() < 0.6 else f"{v:.2f} EUR"

    raw["refund_eur"] = [money(v) for v in raw["refund_eur"]]

    # Exact duplicates (an export that ran twice for some rows).
    duplicates = raw.sample(n=25, random_state=SEED)
    raw = pd.concat([raw, duplicates]).sort_values("ticket_id", kind="stable").reset_index(drop=True)

    # Messy column names, as they often come from spreadsheets.
    return raw.rename(
        columns={
            "ticket_id": "Ticket ID",
            "created_at": "Created At",
            "customer_id": "Customer ID",
            "plan": "Plan",
            "country": "Country",
            "channel": "Channel ",
            "category": "Category",
            "priority": "Priority",
            "subject": "Subject",
            "agent_id": "Agent",
            "status": "Status",
            "first_response_minutes": "First Response (min)",
            "resolution_hours": "Resolution (hours)",
            "satisfaction": "Satisfaction (1-5)",
            "refund_eur": "Refund Amount",
        }
    )


def main() -> None:
    rng = np.random.default_rng(SEED)
    clean, agents = make_clean(rng)
    raw = make_raw(clean, rng)
    clean.to_csv(OUT_DIR / "support_tickets.csv", index=False)
    raw.to_csv(OUT_DIR / "support_tickets_raw.csv", index=False)
    agents.to_csv(OUT_DIR / "agents.csv", index=False)
    print(f"clean: {clean.shape}, raw: {raw.shape}, agents: {agents.shape}")


if __name__ == "__main__":
    main()
