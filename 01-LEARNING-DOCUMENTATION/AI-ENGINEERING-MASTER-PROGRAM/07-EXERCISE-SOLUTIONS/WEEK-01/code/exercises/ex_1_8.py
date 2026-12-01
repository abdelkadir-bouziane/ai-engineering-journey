"""Solutions to Exercises 1.8.1 (satisfaction by channel with uncertainty) and 1.8.2 (fixed chart)."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from paths import DATA_DIR

OUT = Path("figures")


def satisfaction_by_channel(tickets: pd.DataFrame) -> pd.DataFrame:
    """Mean satisfaction per channel with an approximate 95% confidence interval."""
    stats = tickets.groupby("channel")["satisfaction"].agg(["mean", "std", "count"])
    stats["ci95"] = 1.96 * stats["std"] / np.sqrt(stats["count"])
    return stats.sort_values("mean")


def plot_satisfaction_by_channel(stats: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.errorbar(stats["mean"], stats.index, xerr=stats["ci95"], fmt="o", capsize=4, color="#4C72B0")
    for channel, row in stats.iterrows():
        ax.annotate(f"n={int(row['count'])}", (row["mean"] + row["ci95"] + 0.02, channel), va="center")
    ax.set(xlim=(3.6, 4.5), xlabel="Mean satisfaction (1-5), with 95% confidence interval",
           title="No channel is clearly worse: the intervals overlap")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def plot_category_shares_fixed(tickets: pd.DataFrame, path: Path) -> None:
    """Exercise 1.8.2: the corrected version of the bad pie chart."""
    shares = tickets["category"].value_counts(normalize=True).sort_values()
    fig, ax = plt.subplots(figsize=(7, 3.5))
    bars = ax.barh(shares.index, shares.values * 100, color="#55A868")
    ax.bar_label(bars, fmt="%.0f%%", padding=3)
    ax.set(xlim=(0, 40), xlabel="Share of tickets (%)", title="Technical issues are a third of all tickets")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    data = pd.read_csv(DATA_DIR / "support_tickets.csv")
    table = satisfaction_by_channel(data)
    print(table.round(3))
    plot_satisfaction_by_channel(table, OUT / "ex_1_8_1_satisfaction_by_channel.png")
    plot_category_shares_fixed(data, OUT / "ex_1_8_2_category_shares.png")
