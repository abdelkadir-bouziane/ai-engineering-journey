# Lesson 2.5: Unsupervised Learning: K-Means Clustering

| | |
|---|---|
| **Week** | 2 - Machine Learning Fundamentals |
| **Estimated time** | 60 minutes |
| **Prerequisites** | Lesson 2.4 |
| **Theory** | Ebook Chapter 6, sections 6.9 and 6.10 ([read the source](../../../../KINDLE-EBOOK-SOURCE/chapters/part-1/ch06-classical-machine-learning-algorithms.md#69-k-means-clustering)) |
| **Code** | [`../code/lesson_05_clustering.py`](../code/lesson_05_clustering.py) · figure saved to `code/figures/` |

## Learning Objectives

By the end of this lesson, you will be able to:

1. Prepare features for distance-based clustering (transformation and scaling).
2. Run K-Means and choose the number of clusters with inertia, the silhouette score and judgment.
3. Profile and name clusters so that a business team can use them.
4. Visualize clusters in two dimensions with PCA.
5. Check whether a clustering is stable before trusting it.

## Concept Recap

**Clustering** groups examples without labels. **K-Means** places `k` centroids, assigns each example to the nearest one, moves each centroid to the mean of its examples, and repeats; it minimizes the **inertia** (total squared distance to centroids). Because it relies on distances, features must be on comparable scales, and strongly skewed features should be transformed first. There is no "correct" `k`: you combine the **elbow** of the inertia curve, the **silhouette score** (how much closer points are to their own cluster than to the next one), and above all usefulness. **PCA** projects data onto the directions of largest variance, which makes a 2-D picture of high-dimensional clusters possible (Chapter 6, sections 6.9 and 6.10).

| Term | Definition |
|---|---|
| **Centroid** | The mean of the examples of a cluster |
| **Inertia** | Sum of squared distances from examples to their centroid (lower is tighter) |
| **Silhouette score** | From -1 to 1; higher means better separated clusters |
| **Adjusted Rand index (ARI)** | Agreement between two clusterings, 1 = identical, about 0 = random |

## Step 1: Behavioral Features, Transformed and Scaled

```python
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from churn_data import load_customers

pd.set_option("display.width", 120)

customers = load_customers()
behavior = pd.DataFrame({
    "seats": customers["seats"],
    "monthly_fee": customers["monthly_fee"],
    "logins_per_active_user": customers["logins_30d"] / customers["active_users"].clip(lower=1),
    "features_used": customers["features_used"],
    "last_login_days_ago": customers["last_login_days_ago"],
    "support_tickets_90d": customers["support_tickets_90d"],
})
print(behavior.describe().T[["50%", "max"]].round(1))

skewed = ["seats", "monthly_fee", "logins_per_active_user", "last_login_days_ago", "support_tickets_90d"]
features = behavior.assign(**{c: np.log1p(behavior[c]) for c in skewed})
X = StandardScaler().fit_transform(features)
print("scaled shape:", X.shape)
```

**Expected output**

```text
                         50%      max
seats                    5.0    333.0
monthly_fee             75.0  16983.0
logins_per_active_user   5.0     31.5
features_used            5.0     12.0
last_login_days_ago      2.0    200.0
support_tickets_90d      1.0      7.0
scaled shape: (5000, 6)
```

**How it works**

- Segments should describe **behavior**, so the clustering uses usage and support features only. Churn is deliberately excluded: it will be used afterwards to check whether the segments are meaningful, not to build them.
- Several features are heavily skewed (maximum seats and fees far above the median). Without the logarithm, a handful of very large accounts would dominate every distance and form clusters of their own.
- Standardization then gives every feature the same weight in the distance (Chapter 7, section 7.3). Clustering has no train/test split here because there is no prediction to evaluate; when clusters will be assigned to new customers, the scaler must be fitted once and reused, as in a pipeline.

## Step 2: How Many Clusters?

```python
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

for k in range(2, 9):
    kmeans = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
    silhouette = silhouette_score(X, kmeans.labels_, sample_size=2000, random_state=42)
    print(f"k={k}  inertia={kmeans.inertia_:8.0f}  silhouette={silhouette:.3f}")
```

**Expected output**

```text
k=2  inertia=   22396  silhouette=0.243
k=3  inertia=   16870  silhouette=0.251
k=4  inertia=   14948  silhouette=0.220
k=5  inertia=   13538  silhouette=0.201
k=6  inertia=   12486  silhouette=0.197
k=7  inertia=   11579  silhouette=0.198
k=8  inertia=   10850  silhouette=0.197
```

**How it works**

- Inertia always decreases as `k` grows (more centroids are always closer), so its minimum is useless. Look for the **elbow**: the point after which extra clusters bring much smaller gains.
- The silhouette score is highest when clusters are well separated. On real behavioral data, scores between 0.1 and 0.3 are common: customer behavior forms a continuum rather than neat islands, and segments are a useful simplification, not a natural truth.
- `n_init=10` runs K-Means from 10 different starting points (k-means++ initialization) and keeps the best, protecting against poor local optima. `sample_size` computes the silhouette on a random sample of 2,000 customers, because the exact computation grows with the square of the number of examples.
- By the numbers alone, `k = 3` is the best candidate: it has the highest silhouette, and the inertia curve bends most clearly there (the gain from 2 to 3 clusters is large; later gains are much smaller).
- The lesson nevertheless continues with `k = 4`, as a deliberate business judgment. With three clusters, all large accounts form a single group, whatever their engagement. The fourth cluster separates large accounts that are less engaged and open more tickets from large, engaged ones, a distinction that matters to account managers, at the cost of a slightly lower silhouette (0.22 instead of 0.25). This is how `k` is chosen in practice: metrics narrow the options, usefulness decides. Compare the profiles for `k = 3` and `k = 5` yourself.

## Step 3: Profile and Name the Clusters

```python
kmeans = KMeans(n_clusters=4, n_init=10, random_state=42).fit(X)
profile = behavior.assign(cluster=kmeans.labels_, churned=customers["churned"]).groupby("cluster").agg(
    customers=("seats", "size"),
    median_seats=("seats", "median"),
    median_fee=("monthly_fee", "median"),
    logins_per_user=("logins_per_active_user", "median"),
    features_used=("features_used", "mean"),
    days_since_login=("last_login_days_ago", "median"),
    tickets=("support_tickets_90d", "mean"),
    churn_rate=("churned", "mean"),
)
print(profile.round(2).to_string())
```

**Expected output**

```text
         customers  median_seats  median_fee  logins_per_user  features_used  days_since_login  tickets  churn_rate
cluster
0             1488           2.0        30.0             7.00           6.70               1.0     0.59        0.10
1             1359           2.0        30.0             3.00           3.15               6.0     1.48        0.24
2              914          24.0       805.0             3.43           3.19               5.0     2.30        0.12
3             1239          16.0       525.0             6.58           6.63               1.0     1.09        0.07
```

**How it works**

- A cluster becomes useful only once it is described in business terms. Medians are used for skewed features, means for the others.
- Read the table column by column and give each cluster a name that a customer-success manager would understand. Here, the four clusters form a simple grid of size and engagement: **small engaged teams** (cluster 0: 2 seats, frequent logins, many features), **small disengaged accounts** (cluster 1: few logins and features, last login about a week ago), **large, less engaged accounts** (cluster 2: about 24 seats, more support tickets) and **large engaged accounts** (cluster 3).
- The churn rate per cluster was **not** used to build the clusters, so it is an independent check: it ranges from 7% for large engaged accounts to 24% for small disengaged ones. Segments with such different churn rates capture real behavioral differences, and a team can design a different action for each (for example, re-activation campaigns for small disengaged accounts and support reviews for large, ticket-heavy ones).

## Step 4: A Picture with PCA

```python
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.decomposition import PCA

pca = PCA(n_components=2, random_state=42)
coordinates = pca.fit_transform(X)
print("variance explained by 2 components:", pca.explained_variance_ratio_.round(3), "total",
      round(pca.explained_variance_ratio_.sum(), 3))

Path("figures").mkdir(exist_ok=True)
fig, ax = plt.subplots(figsize=(7, 5))
scatter = ax.scatter(coordinates[:, 0], coordinates[:, 1], c=kmeans.labels_, s=6, cmap="tab10", alpha=0.6)
ax.legend(*scatter.legend_elements(), title="cluster", loc="best")
ax.set(title="Customer segments projected on the first two principal components",
       xlabel="principal component 1", ylabel="principal component 2")
fig.tight_layout()
fig.savefig("figures/kmeans_pca.png", dpi=110)
plt.close(fig)
loadings = pd.DataFrame(pca.components_.T, index=behavior.columns, columns=["PC1", "PC2"]).round(2)
print(loadings.to_string())
```

**Expected output**

```text
variance explained by 2 components: [0.376 0.345] total 0.721
                         PC1   PC2
seats                  -0.23  0.64
monthly_fee            -0.23  0.64
logins_per_active_user  0.52  0.26
features_used           0.53  0.23
last_login_days_ago    -0.46 -0.21
support_tickets_90d    -0.36  0.15
```

![K-Means clusters on two principal components](../code/figures/kmeans_pca.png)

**How it works**

- PCA finds the two directions along which the six scaled features vary most and projects every customer onto them. The explained-variance ratio tells you how much of the original spread the picture keeps: well below 100%, so overlaps in the plot can be an artifact of the projection.
- The **loadings** show what each component means: a component with large weights on seats and fee is a "size" axis; one dominated by logins, features and recency is an "engagement" axis. Naming the axes makes the picture readable.
- PCA is used here for visualization only. The clustering itself was done in the full six-dimensional space.

## Step 5: Is the Clustering Stable?

```python
from sklearn.metrics import adjusted_rand_score

reference = kmeans.labels_
for seed in [1, 2]:
    other = KMeans(n_clusters=4, n_init=10, random_state=seed).fit(X).labels_
    print(f"different seed {seed}: ARI = {adjusted_rand_score(reference, other):.3f}")

rng = np.random.default_rng(0)
half = rng.choice(len(X), size=len(X) // 2, replace=False)
on_half = KMeans(n_clusters=4, n_init=10, random_state=42).fit(X[half])
print(f"fitted on a random half, applied to everyone: ARI = {adjusted_rand_score(reference, on_half.predict(X)):.3f}")
```

**Expected output**

```text
different seed 1: ARI = 0.998
different seed 2: ARI = 0.985
fitted on a random half, applied to everyone: ARI = 0.884
```

**How it works**

- The **adjusted Rand index** compares two clusterings regardless of how clusters are numbered: 1 means identical groupings, about 0 means no more agreement than chance.
- Changing the random seed tests sensitivity to initialization; fitting on half of the customers tests sensitivity to the data itself. High values on both mean the segments are a robust feature of the data, not an accident of one run.
- If stability were low, the business should not build processes on these segments: try fewer clusters, different features or another algorithm (Chapter 6, section 6.9).

## Common Mistakes

| Mistake | Symptom | Fix |
|---|---|---|
| Clustering unscaled features | One large-valued feature decides everything | Standardize (after transforming skewed features) |
| Including the target in the clustering features | Circular "segments" that just restate the target | Cluster on behavior; use the target only to describe clusters |
| Picking `k` by the lowest inertia | Always the largest `k` | Elbow, silhouette and usefulness together |
| Reporting cluster numbers without profiles | Segments nobody can act on | Profile and name every cluster |
| Trusting one run | Segments that change next month | Check stability across seeds and subsamples |
| Reading a PCA plot as the truth | False overlaps or separations | Check the explained variance; cluster in the full space |

## Best Practices

- Decide the purpose of the segments first (marketing actions, product decisions), then choose features accordingly.
- Prefer a small number of interpretable clusters.
- Keep the fitted scaler and K-Means model to assign new customers consistently (`predict`).
- Re-run the segmentation periodically and compare with ARI: changes in segments are a form of drift.

## Real-World Use Cases

- **Customer segmentation** for marketing, pricing and customer success.
- **Grouping support tickets or documents** by topic, using embeddings instead of hand-made features (Weeks 4 and 6).
- **Anomaly detection:** examples far from every centroid are candidates for investigation.
- **Evaluation of LLM applications:** clustering user questions reveals the main types of requests, which guides the construction of evaluation datasets (Week 13).

## Knowledge Check

1. **KC 2.5.1** Why was churn excluded from the clustering features, and how was it used instead?
2. **KC 2.5.2** Why can't you choose `k` by minimizing inertia?
3. **KC 2.5.3** What does a silhouette score of about 0.2 tell you about customer behavior?
4. **KC 2.5.4** What do PCA loadings tell you, and why can a 2-D PCA plot be misleading?
5. **KC 2.5.5** Describe two ways to test the stability of a clustering.

Answers: [07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md](../../../07-EXERCISE-SOLUTIONS/WEEK-02/knowledge-check-answers.md)

## Further Reading

- [scikit-learn: Clustering](https://scikit-learn.org/stable/modules/clustering.html) - overview of algorithms with a comparison chart.
- [scikit-learn: Selecting the number of clusters with silhouette analysis](https://scikit-learn.org/stable/auto_examples/cluster/plot_kmeans_silhouette_analysis.html).

> **Verification note:** every code block was executed on 2026-12-01 with scikit-learn 1.9.1; the outputs and figure shown are the real ones.
