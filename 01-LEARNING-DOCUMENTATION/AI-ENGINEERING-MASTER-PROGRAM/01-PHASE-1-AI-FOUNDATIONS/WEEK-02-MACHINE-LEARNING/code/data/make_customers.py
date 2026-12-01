"""Generate the synthetic SaaS customer dataset used in the Week 2 lessons.

The fictional company is the same as in Week 1 (a SaaS product with a support team).
Each row is a customer observed on a reference date (2026-07-01); the target `churned`
says whether the customer cancelled during the following 90 days.

The data has a known structure, so the lessons can check what models recover:
- non-linear effects (very low usage, very recent signup) and interactions
  (new customers who did not complete onboarding; many tickets AND low satisfaction);
- structural missing values (no response time without tickets; satisfaction only
  when a survey was answered);
- one leaking column, `retention_offer_sent`, which the CRM sets when a customer clicks
  "cancel subscription": it is a consequence of churn and must never be used as a feature.

Run from the `code` folder:  uv run python data/make_customers.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 7
N_CUSTOMERS = 5_000
REFERENCE_DATE = pd.Timestamp("2026-07-01")
OUT = Path(__file__).resolve().parent / "customers.csv"


def generate(seed: int = SEED, n: int = N_CUSTOMERS) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    plan = rng.choice(["basic", "pro", "enterprise"], n, p=[0.5, 0.35, 0.15])
    monthly_share = np.select([plan == "basic", plan == "pro"], [0.65, 0.45], 0.2)
    billing_cycle = np.where(rng.random(n) < monthly_share, "monthly", "annual")

    seats_mean = np.select([plan == "basic", plan == "pro"], [2.0, 12.0], 80.0)
    seats = np.maximum(1, np.round(rng.lognormal(np.log(seats_mean), 0.5))).astype(int)
    price = np.select([plan == "basic", plan == "pro"], [15.0, 35.0], 60.0)
    monthly_fee = np.round(seats * price * np.where(billing_cycle == "annual", 0.85, 1.0), 2)

    days_since_signup = rng.integers(10, 1_270, n)
    signup_date = REFERENCE_DATE - pd.to_timedelta(days_since_signup, unit="D")
    tenure_months = days_since_signup / 30.44

    engagement = rng.normal(0, 1, n)  # hidden: drives usage, never given to the model
    adoption = 1 / (1 + np.exp(-(0.6 + 0.9 * engagement)))
    active_users = rng.binomial(seats, adoption)
    logins_30d = rng.poisson(np.maximum(active_users, 1) * np.exp(1.6 + 0.5 * engagement))
    features_used = np.clip(np.round(5 + 2.2 * engagement + rng.normal(0, 1.5, n)), 1, 12).astype(int)
    last_login_days_ago = np.round(rng.exponential(np.exp(1.2 - 0.9 * engagement))).astype(int)
    onboarding_completed = rng.random(n) < np.clip(0.35 + 0.02 * tenure_months, 0, 0.95)

    tickets = rng.poisson(0.5 + 0.12 * np.sqrt(seats) + 1.2 * (engagement < -0.5))
    first_response = np.where(tickets > 0, np.round(rng.lognormal(3.3, 0.8, n), 1), np.nan)
    sat_raw = np.clip(np.round(4.6 - 0.015 * np.nan_to_num(first_response) + rng.normal(0, 0.9, n)), 1, 5)
    answered = (tickets > 0) & (rng.random(n) < 0.6)
    satisfaction = np.where(answered, sat_raw, np.nan)
    payment_failures = rng.poisson(np.where(plan == "basic", 0.35, 0.15))

    country = rng.choice(["FR", "DE", "US", "GB", "ES", "MA", "NL", "IT"], n,
                         p=[0.25, 0.15, 0.18, 0.1, 0.1, 0.08, 0.08, 0.06])
    industry = rng.choice(["retail", "tech", "finance", "healthcare", "education", "other"], n,
                          p=[0.2, 0.25, 0.15, 0.12, 0.13, 0.15]).astype(object)
    industry[rng.random(n) < 0.03] = None

    logins_per_active = logins_30d / np.maximum(active_users, 1)
    unhappy_heavy_support = (tickets >= 3) & (np.nan_to_num(satisfaction, nan=3) <= 2)
    logit = (
        -1.9
        + 0.9 * (billing_cycle == "monthly")
        - 0.04 * np.minimum(tenure_months, 30)
        + 2.0 * ((tenure_months < 3) & ~onboarding_completed)
        + 2.4 * (logins_per_active < 2)
        - 0.1 * features_used
        + 0.6 * payment_failures
        + 2.2 * unhappy_heavy_support
        + 1.2 * (last_login_days_ago > 14)
        - 0.8 * (plan == "enterprise")
        + rng.normal(0, 0.3, n)
    )
    churned = rng.random(n) < 1 / (1 + np.exp(-logit))
    retention_offer_sent = np.where(churned, rng.random(n) < 0.7, rng.random(n) < 0.04)

    return pd.DataFrame(
        {
            "customer_id": [f"C-{10_000 + i}" for i in range(n)],
            "signup_date": signup_date.strftime("%Y-%m-%d"),
            "plan": plan,
            "billing_cycle": billing_cycle,
            "seats": seats,
            "monthly_fee": monthly_fee,
            "country": country,
            "industry": industry,
            "active_users": active_users,
            "logins_30d": logins_30d,
            "features_used": features_used,
            "last_login_days_ago": last_login_days_ago,
            "onboarding_completed": onboarding_completed,
            "support_tickets_90d": tickets,
            "avg_first_response_min": first_response,
            "satisfaction_score": satisfaction,
            "payment_failures_12m": payment_failures,
            "retention_offer_sent": retention_offer_sent,
            "churned": churned.astype(int),
        }
    )


if __name__ == "__main__":
    customers = generate()
    customers.to_csv(OUT, index=False)
    print(f"{OUT.name}: {customers.shape}, churn rate {customers['churned'].mean():.3f}")
