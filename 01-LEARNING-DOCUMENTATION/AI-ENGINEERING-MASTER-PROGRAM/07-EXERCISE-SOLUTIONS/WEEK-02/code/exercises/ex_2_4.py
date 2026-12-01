"""Solutions to Exercises 2.4.1 and 2.4.2: importance of correlated features, early stopping."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import StratifiedKFold, cross_val_score

import paths  # noqa: F401
from churn_data import load_customers, prepare, split

CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)


def careful_boosting() -> HistGradientBoostingClassifier:
    """The early-stopping model of Lesson 2.4, Step 3."""
    return HistGradientBoostingClassifier(learning_rate=0.05, max_iter=1000, max_leaf_nodes=15,
                                          early_stopping=True, validation_fraction=0.15,
                                          n_iter_no_change=30, random_state=42)


def churn_split() -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    customers = load_customers()
    return split(prepare(customers), customers["churned"])


# Exercise 2.4.1 ---------------------------------------------------------------
def with_noisy_copy(X: pd.DataFrame, seed: int) -> pd.DataFrame:
    """Add `logins_30d_copy`: logins_30d plus a little noise, a strongly correlated twin."""
    rng = np.random.default_rng(seed)
    return X.assign(logins_30d_copy=X["logins_30d"] + rng.normal(0, 0.5, len(X)))


def importance_with_copy() -> pd.Series:
    """Permutation importance (ROC AUC drop on the test set) when the twin is present."""
    X_train, X_test, y_train, y_test = churn_split()
    X_train, X_test = with_noisy_copy(X_train, seed=0), with_noisy_copy(X_test, seed=1)
    model = careful_boosting().fit(X_train, y_train)
    result = permutation_importance(model, X_test, y_test, scoring="roc_auc", n_repeats=10,
                                    random_state=42, n_jobs=-1)
    return pd.Series(result.importances_mean, index=X_test.columns).sort_values(ascending=False)


def drop_column_scores(groups: dict[str, list[str]]) -> pd.DataFrame:
    """Cross-validated ROC AUC (training data, twin included) after removing each group."""
    X_train, _, y_train, _ = churn_split()
    X_train = with_noisy_copy(X_train, seed=0)
    rows = {}
    for name, columns in groups.items():
        scores = cross_val_score(careful_boosting(), X_train.drop(columns=columns), y_train,
                                 cv=CV, scoring="roc_auc", n_jobs=-1)
        rows[name] = {"mean": scores.mean(), "std": scores.std()}
    return pd.DataFrame(rows).T


# Exercise 2.4.2 ---------------------------------------------------------------
def early_stopping_curve(figure_path: Path | None = None) -> pd.DataFrame:
    """Training and validation loss per iteration of the early-stopping model."""
    X_train, _, y_train, _ = churn_split()
    model = careful_boosting().set_params(scoring="loss").fit(X_train, y_train)
    # With scoring="loss", scikit-learn stores the NEGATIVE log loss (higher is better).
    curve = pd.DataFrame({"train_loss": -model.train_score_, "validation_loss": -model.validation_score_})
    if figure_path is not None:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        ax = curve.plot(figsize=(7, 4), title="Boosting: log loss per iteration")
        best = int(curve["validation_loss"].idxmin())
        ax.axvline(best, color="gray", linestyle="--", label=f"best validation ({best})")
        ax.set_xlabel("iteration (0 = initial constant prediction)")
        ax.set_ylabel("log loss")
        ax.legend()
        plt.tight_layout()
        plt.savefig(figure_path, dpi=120)
        plt.close()
    return curve


if __name__ == "__main__":
    importance = importance_with_copy()
    print(importance.head(4).round(3).to_string())
    print("logins_30d_copy rank:", list(importance.index).index("logins_30d_copy") + 1,
          "importance:", round(importance["logins_30d_copy"], 3))
    print(drop_column_scores({
        "all features": [],
        "without logins_30d": ["logins_30d"],
        "without the copy": ["logins_30d_copy"],
        "without both": ["logins_30d", "logins_30d_copy"],
        "without active_users": ["active_users"],
    }).round(3).to_string())
    X_train, _, y_train, _ = churn_split()
    model = careful_boosting().fit(X_train, y_train)
    curve = early_stopping_curve(Path("figures") / "early_stopping.png")
    best = int(curve["validation_loss"].idxmin())
    print(f"{model.n_iter_} iterations, {len(model._predictors)} trees kept; best validation loss "
          f"{curve['validation_loss'].min():.4f} at iteration {best}, "
          f"{curve['validation_loss'].iloc[-1]:.4f} at the end")
    print(f"training loss at iteration {best}: {curve['train_loss'][best]:.4f}, "
          f"at the end: {curve['train_loss'].iloc[-1]:.4f}")
