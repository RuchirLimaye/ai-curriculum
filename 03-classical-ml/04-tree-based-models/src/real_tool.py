"""Track B: Decision Tree vs Random Forest vs Gradient Boosting on Breast Cancer data."""
from pathlib import Path
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier


def load_tree_dataset(seed: int = 42):
    data = load_breast_cancer()
    return train_test_split(
        data.data, data.target, test_size=0.25, random_state=seed, stratify=data.target
    )


def generate_tree_comparison_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "tree_vs_forest_vs_gb.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_tree_dataset()
    depths = [1, 2, 3, 4, 5, 7, 10, 15]
    dt_tr, dt_te = [], []
    for d in depths:
        dt = DecisionTreeClassifier(max_depth=d, random_state=42).fit(X_tr, y_tr)
        dt_tr.append(accuracy_score(y_tr, dt.predict(X_tr)))
        dt_te.append(accuracy_score(y_te, dt.predict(X_te)))

    rf = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_tr, y_tr)
    gb = GradientBoostingClassifier(n_estimators=100, learning_rate=0.1, random_state=42).fit(X_tr, y_tr)
    rf_acc = accuracy_score(y_te, rf.predict(X_te))
    gb_acc = accuracy_score(y_te, gb.predict(X_te))

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    axes[0].plot(depths, dt_tr, "o-", label="Single Tree Train")
    axes[0].plot(depths, dt_te, "s--", label="Single Tree Test")
    axes[0].axhline(rf_acc, color="green", linestyle=":", linewidth=2, label=f"Random Forest ({rf_acc:.3f})")
    axes[0].axhline(gb_acc, color="purple", linestyle="-.", linewidth=2, label=f"Gradient Boosting ({gb_acc:.3f})")
    axes[0].set_xlabel("Max Depth")
    axes[0].set_ylabel("Accuracy")
    axes[0].set_title("Single Tree Overfit vs Ensembles")
    axes[0].legend(fontsize=8)
    axes[0].grid(True, alpha=0.3)

    top_idx = np.argsort(rf.feature_importances_)[-8:]
    axes[1].barh(range(len(top_idx)), rf.feature_importances_[top_idx])
    axes[1].set_yticks(range(len(top_idx)))
    axes[1].set_yticklabels([f"feat_{i}" for i in top_idx])
    axes[1].set_xlabel("Gini Importance")
    axes[1].set_title("Top 8 Random Forest Features")

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_tree_comparison_plot()
    print(f"Saved plot to {p}")
