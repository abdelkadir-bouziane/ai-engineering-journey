"""Runnable code of 05-clustering-with-kmeans.md.

Generated from the lesson by tools/run_lesson.py. Run it from this folder:

    uv run python lesson_05_clustering.py
"""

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

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

for k in range(2, 9):
    kmeans = KMeans(n_clusters=k, n_init=10, random_state=42).fit(X)
    silhouette = silhouette_score(X, kmeans.labels_, sample_size=2000, random_state=42)
    print(f"k={k}  inertia={kmeans.inertia_:8.0f}  silhouette={silhouette:.3f}")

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

from sklearn.metrics import adjusted_rand_score

reference = kmeans.labels_
for seed in [1, 2]:
    other = KMeans(n_clusters=4, n_init=10, random_state=seed).fit(X).labels_
    print(f"different seed {seed}: ARI = {adjusted_rand_score(reference, other):.3f}")

rng = np.random.default_rng(0)
half = rng.choice(len(X), size=len(X) // 2, replace=False)
on_half = KMeans(n_clusters=4, n_init=10, random_state=42).fit(X[half])
print(f"fitted on a random half, applied to everyone: ARI = {adjusted_rand_score(reference, on_half.predict(X)):.3f}")
