"""Runnable code of 08-visualization-and-notebooks.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_08_visualization.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to files, without a window (scripts and servers)
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

FIGURES = Path("figures")
FIGURES.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid", context="notebook")

tickets = pd.read_csv("data/support_tickets.csv", parse_dates=["created_at"])
tickets["priority"] = pd.Categorical(
    tickets["priority"], categories=["low", "medium", "high", "urgent"], ordered=True
)
print(tickets.shape, "| figures go to", FIGURES.resolve().name + "/")

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(tickets["first_response_minutes"], bins=60, color="#4C72B0")
median = tickets["first_response_minutes"].median()
ax.axvline(median, color="black", linestyle="--", label=f"median = {median:.0f} min")
ax.set(title="Most tickets get a first response within an hour, but the tail is long",
       xlabel="First response time (minutes)", ylabel="Number of tickets")
ax.legend()
fig.tight_layout()
fig.savefig(FIGURES / "01_first_response_histogram.png", dpi=110)
plt.close(fig)
print("saved", sorted(p.name for p in FIGURES.glob("01_*")))

counts = tickets["category"].value_counts().sort_values()
fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.barh(counts.index, counts.values, color="#55A868")
ax.bar_label(bars, padding=3)
ax.set(title="Technical issues are the largest ticket category", xlabel="Number of tickets")
ax.set_xlim(0, counts.max() * 1.12)
fig.tight_layout()
fig.savefig(FIGURES / "02_tickets_by_category.png", dpi=110)
plt.close(fig)
print(counts.to_dict())

fig, ax = plt.subplots(figsize=(8, 4.5))
sns.boxplot(data=tickets, x="priority", y="first_response_minutes", hue="priority",
            palette="Blues", legend=False, showfliers=False, ax=ax)
ax.set(title="Higher priorities get faster first responses (outliers hidden)",
       xlabel="Priority", ylabel="First response time (minutes)")
fig.tight_layout()
fig.savefig(FIGURES / "03_response_by_priority.png", dpi=110)
plt.close(fig)
print(tickets.groupby("priority", observed=True)["first_response_minutes"].median().round(1).to_dict())

weekly = tickets.set_index("created_at").resample("W-SUN")["ticket_id"].count()
print("last week label:", weekly.index[-1].date(), "| last ticket:", tickets["created_at"].max())
weekly = weekly[weekly.index <= tickets["created_at"].max()]  # keep complete weeks only
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(weekly.index, weekly.values, marker="o", label="tickets per week")
ax.plot(weekly.index, weekly.rolling(4, min_periods=1).mean(), linestyle="--",
        label="4-week moving average")
ax.set(title="Weekly ticket volume is stable around 165 tickets", ylabel="Tickets", ylim=(0, None))
ax.legend()
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(FIGURES / "04_weekly_volume.png", dpi=110)
plt.close(fig)
print("weekly range:", int(weekly.min()), "to", int(weekly.max()))

rated = tickets.dropna(subset=["satisfaction"]).astype({"satisfaction": int})
fig, ax = plt.subplots(figsize=(8, 4.5))
sns.boxplot(data=rated, x="satisfaction", y="first_response_minutes", hue="satisfaction",
            palette="RdYlGn", legend=False, showfliers=False, ax=ax)
ax.set(title="Unhappy customers waited much longer for a first response",
       xlabel="Satisfaction score", ylabel="First response time (minutes)")
fig.tight_layout()
fig.savefig(FIGURES / "05_response_vs_satisfaction.png", dpi=110)
plt.close(fig)

# Spearman correlation = Pearson correlation of the ranks (no extra library needed).
correlation = rated["first_response_minutes"].rank().corr(rated["satisfaction"].rank())
print(f"Spearman rank correlation: {correlation:.2f} (n={len(rated)})")

fig, axes = plt.subplots(2, 2, figsize=(11, 7))
channel_counts = tickets["channel"].value_counts().sort_values()
axes[0, 0].barh(channel_counts.index, channel_counts.values, color="#8172B2")
axes[0, 0].set(title="Tickets by channel")

axes[0, 1].hist(tickets["resolution_hours"].dropna(), bins=50, color="#C44E52")
axes[0, 1].set(title="Resolution time (hours)", xlim=(0, 150))

satisfaction_by_plan = tickets.groupby("plan")["satisfaction"].mean().sort_values()
axes[1, 0].scatter(satisfaction_by_plan.values, satisfaction_by_plan.index, s=120, color="#DD8452")
axes[1, 0].set(title="Mean satisfaction by plan (rated tickets)", xlim=(1, 5))

status_share = tickets["status"].value_counts(normalize=True)
axes[1, 1].bar(status_share.index, status_share.values, color="#64B5CD")
axes[1, 1].set(title="Status share", ylim=(0, 1))

fig.suptitle("Support overview, January-March 2026", fontsize=14)
fig.tight_layout()
fig.savefig(FIGURES / "06_dashboard.png", dpi=110)
plt.close(fig)
print(sorted(p.name for p in FIGURES.glob("*.png")))
