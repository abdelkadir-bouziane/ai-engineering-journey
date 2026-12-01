# Lesson 1.8: Data Visualization and Jupyter Notebooks

| | |
|---|---|
| **Week** | 1 - Advanced Python for AI |
| **Estimated time** | 45 minutes |
| **Prerequisites** | Lessons 1.6 and 1.7 |
| **Theory** | Ebook Chapter 3, section 3.10 and Chapter 2, section 2.9 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch03-numerical-computing-and-data-manipulation.md#310-exploratory-data-analysis-and-visualization)) |
| **Code** | [`../code/lesson_08_visualization.py`](../code/lesson_08_visualization.py) · figures saved to `code/figures/` |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Use Matplotlib's figure-and-axes model to build and save charts from scripts.
2. Choose a chart type from the question you want to answer.
3. Create statistical charts quickly with seaborn from a DataFrame.
4. Combine several charts into one readable figure.
5. Work with Jupyter notebooks in VS Code professionally: kernels, autoreload, clean outputs and reproducibility.

## Concept Recap

**Exploratory data analysis (EDA)** means getting to know a dataset before modeling it: distributions, relationships, anomalies. Charts are the fastest way to see them, but only if each chart answers a precise question with honest encodings. Chapter 3 gives the chart-selection table and the principles (labeled axes with units, bars starting at zero, sorted categories, meaningful color). **Matplotlib** builds charts from a **figure** containing one or more **axes**; **seaborn** builds common statistical charts from DataFrames in one call. **Notebooks** are ideal for this exploratory work, provided you control their hidden state (Chapter 2, section 2.9).

| Question | Chart used in this lesson |
|---|---|
| How is a variable distributed? | Histogram (Step 2) |
| How do categories compare? | Sorted bar chart (Step 3) |
| How do distributions differ between groups? | Box plots (Step 4) |
| How does a value evolve over time? | Line chart (Step 5) |
| How are two variables related? | Box plots by group and a rank correlation (Step 6) |

## Step 1: Load the Data and Prepare the Figures Folder

```python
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
```

**Expected output**

```text
(2000, 15) | figures go to figures/
```

**How it works**

- `matplotlib.use("Agg")` selects a non-interactive backend that writes image files. In a notebook, you skip this line and charts appear inline.
- `sns.set_theme` applies a clean style to every chart, including pure Matplotlib ones.
- The priority becomes an ordered category, so every chart orders priorities by meaning, not alphabetically.

## Step 2: Distribution: a Histogram

```python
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
```

**Expected output**

```text
saved ['01_first_response_histogram.png']
```

![Histogram of first response times](../code/figures/01_first_response_histogram.png)

**How it works**

- `plt.subplots()` returns a **figure** (the image) and an **axes** (the plot). Calling methods on `ax` (`hist`, `axvline`, `set`) instead of global `plt.*` functions keeps code explicit, which matters as soon as a figure has several plots.
- The title states the **finding**, not just the variable. A reader should understand the point of the chart in two seconds.
- A reference line at the median makes the skew visible: the bulk is on the left, the long tail on the right (Chapter 3, section 3.10).
- `plt.close(fig)` frees memory. In a script that creates many charts, forgetting it eventually exhausts memory.

## Step 3: Comparing Categories: a Sorted Bar Chart

```python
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
```

**Expected output**

```text
{'other': 171, 'shipping': 242, 'account': 392, 'billing': 513, 'technical': 682}
```

![Tickets by category](../code/figures/02_tickets_by_category.png)

**How it works**

- Horizontal bars (`barh`) keep long category names readable.
- Categories are **sorted by value**, so the ranking is obvious. Without a natural order, always sort.
- `bar_label` writes the exact values, which saves the reader from estimating lengths. The axis starts at zero, so bar lengths are honest.

## Step 4: Distributions by Group: Box Plots with seaborn

```python
fig, ax = plt.subplots(figsize=(8, 4.5))
sns.boxplot(data=tickets, x="priority", y="first_response_minutes", hue="priority",
            palette="Blues", legend=False, showfliers=False, ax=ax)
ax.set(title="Higher priorities get faster first responses (outliers hidden)",
       xlabel="Priority", ylabel="First response time (minutes)")
fig.tight_layout()
fig.savefig(FIGURES / "03_response_by_priority.png", dpi=110)
plt.close(fig)
print(tickets.groupby("priority", observed=True)["first_response_minutes"].median().round(1).to_dict())
```

**Expected output**

```text
{'low': 37.8, 'medium': 28.7, 'high': 18.7, 'urgent': 10.6}
```

![First response by priority](../code/figures/03_response_by_priority.png)

**How it works**

- A **box plot** summarizes a distribution: the box spans the first to the third quartile, the line inside is the median, and the whiskers extend to the most extreme values within 1.5 IQR (the same rule as in Lesson 1.7).
- seaborn takes the DataFrame and column names, computes the statistics and draws one box per group.
- `showfliers=False` hides individual outliers to keep the comparison readable. Say so in the title or caption when you do it.
- Assigning `hue` and turning the legend off is how recent seaborn versions expect a palette to be applied per category.

## Step 5: Evolution over Time: a Line Chart

```python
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
```

**Expected output**

```text
last week label: 2026-04-05 | last ticket: 2026-03-30 06:34:00
weekly range: 144 to 182
```

![Weekly ticket volume](../code/figures/04_weekly_volume.png)

**How it works**

- Each weekly value is labeled with the Sunday that **ends** the week (`"W-SUN"`). The data ends on Monday 30 March, so the last group (the week ending 5 April) contains only a few hours of data. Plotted as is, it shows a dramatic "collapse" to 3 tickets that never happened. The filter keeps only weeks whose end date is within the data. **Incomplete periods** at the edges of a time series are one of the most common causes of false alarms in dashboards.
- Lines show change over an ordered axis such as time. The moving average from Lesson 1.6 smooths week-to-week noise.
- `ylim=(0, None)` starts the y axis at zero. A line chart can legitimately start elsewhere to show small variations, but then the title must not exaggerate them.
- `autofmt_xdate` rotates date labels so they do not overlap.

## Step 6: A Relationship: Speed and Satisfaction

```python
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
```

**Expected output**

```text
Spearman rank correlation: -0.44 (n=1090)
```

![First response by satisfaction](../code/figures/05_response_vs_satisfaction.png)

**How it works**

- Satisfaction has only five values, so a scatter plot would show five vertical stripes of overlapping dots. Box plots per score show the relationship much more clearly.
- The **Spearman** correlation measures whether two variables move together in rank order (from -1 to 1), without assuming a straight-line relationship. It is simply the ordinary (Pearson) correlation computed on the ranks of the values, which is how the code computes it. (`Series.corr(method="spearman")` gives the same result but requires the SciPy library.) A clearly negative value confirms what the chart shows: slower responses go with lower scores.
- Correlation is not causation. Here the data was generated with a causal link, but in real data, both variables could be driven by a third one (complex tickets are slow to answer *and* frustrating).
- This chart describes only **rated** tickets, and unhappy customers answer less often (Lesson 1.7). The relationship in the full population is probably even stronger.

## Step 7: Several Charts in One Figure

```python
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
```

**Expected output**

```text
['01_first_response_histogram.png', '02_tickets_by_category.png', '03_response_by_priority.png', '04_weekly_volume.png', '05_response_vs_satisfaction.png', '06_dashboard.png']
```

![Support overview dashboard](../code/figures/06_dashboard.png)

**How it works**

- `plt.subplots(2, 2)` returns a 2 by 2 NumPy array of axes; `axes[row, column]` selects one. Each axes is configured independently.
- `fig.suptitle` gives the whole figure a title; `tight_layout` prevents overlaps.
- Mean satisfaction is shown as **dots**, not bars, because its axis runs over the 1 to 5 scale. A bar encodes a value by its length from zero, so a bar starting at 1 would distort the comparison; a dot encodes it by position only. For counts and shares, bars starting at zero are the right choice.
- Dashboards like this one are useful for monitoring; for explaining a finding, one focused chart is better than four.

## Step 8: Working with Notebooks Professionally

Notebooks are the right tool for exploration like this lesson. Set them up so that they stay reproducible.

**1. Give the notebook your project's environment.** Add the Jupyter kernel package to the dev group, then open or create a `.ipynb` file in VS Code and choose the kernel **`.venv`** (top right, *Select Kernel*).

```bash
uv add --dev ipykernel
```

**2. Import your own code instead of copying it.** Keep functions in modules (for example the cleaning pipeline of Lesson 1.7 in `cleaning.py`) and import them. Turn on automatic reloading in the first cell, so that edits to the module are picked up without restarting:

```text
%load_ext autoreload
%autoreload 2
from cleaning import clean_tickets
```

**3. Keep outputs out of Git.** Outputs make diffs unreadable and can contain data or secrets. Install a Git filter that strips them automatically on commit:

```bash
uv add --dev nbstripout
uv run nbstripout --install
```

**4. Restart and run all before trusting a result.** In VS Code: *Restart* then *Run All*. If a cell fails, the notebook depended on hidden state (Chapter 2, section 2.9).

**5. Promote, do not paste.** When a notebook cell becomes useful beyond exploration, move it into a function in a module, add a test, and import it back. The notebook should end up as a thin, readable story on top of tested code.

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Using global `plt.*` calls in multi-chart code | Titles or data end up on the wrong chart | Work with explicit `fig, ax` objects |
| Bar charts not starting at zero | Small differences look huge | Start bar axes at zero; use dots for scales that do not start at zero |
| Plotting an incomplete last period | A false "drop" at the end of the time series | Keep complete periods only, or mark the last one as partial |
| Unsorted categories | Readers cannot see the ranking | Sort by value unless there is a natural order |
| Titles that name the variable only | The reader must guess the point | State the finding in the title |
| Scatter plot of a discrete variable | Overlapping stripes of points | Box plots per value, or jitter |
| Forgetting `plt.close` in loops | Memory grows until the script crashes | Close every figure after saving |
| Trusting a notebook result without a clean re-run | Irreproducible conclusions | Restart and run all; move logic to modules |

## Best Practices

- One chart, one question, one finding in the title.
- Label axes with units; show exact values when precision matters.
- Use color for meaning (ordered palettes for ordered values) and check charts in grayscale.
- Save figures from scripts with fixed sizes and resolution, so reports are reproducible.
- Notebooks for exploration and communication, modules for logic, Git without outputs.

## Real-World Use Cases

- **Evaluation reports** (Week 13): distributions of scores per question type, latency percentiles, failure categories.
- **Monitoring dashboards** (Week 14): token usage, cost and latency over time.
- **Model analysis** (Weeks 2-3): learning curves, confusion matrices, feature importance charts.
- **Portfolio READMEs** (Week 24): one well-designed chart showing a measured improvement is more convincing than a paragraph.

## Knowledge Check

1. **KC 1.8.1** Which chart would you use to compare the distribution of response times between four channels, and why not a bar chart of means?
2. **KC 1.8.2** Why must a bar chart's axis start at zero, while a line chart may not?
3. **KC 1.8.3** What does the Spearman correlation measure, and why is it preferred to Pearson here?
4. **KC 1.8.4** A notebook gives a result, but "Restart and Run All" fails at cell 12. What does that tell you?
5. **KC 1.8.5** Why should notebook outputs usually be stripped before committing?

Answers: [07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-01/knowledge-check-answers.md)

## Further Reading

- [Matplotlib: Quick start guide](https://matplotlib.org/stable/users/explain/quick_start.html) - figures, axes, and the two interfaces.
- [seaborn tutorial](https://seaborn.pydata.org/tutorial.html) - distributions, categorical plots and relationships.
- [VS Code: Jupyter notebooks](https://code.visualstudio.com/docs/datascience/jupyter-notebooks) - kernels, variables view, debugging cells.

> **Verification note:** every code block of Steps 1-7 was executed on 2026-12-01 with Matplotlib 3.11.2, seaborn 0.13.2 and pandas 3.1.2; the outputs and figures shown are the real ones.
