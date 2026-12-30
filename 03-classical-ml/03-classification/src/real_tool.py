"""Track B: Compare k-NN, Naive Bayes, Logistic Regression, and SVM on Penguin/Iris data."""
from pathlib import Path
import numpy as np
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC


def load_penguin_detective_data(seed: int = 42):
    """Load 2-feature Iris/Penguin-style species classification split (offline-safe)."""
    data = load_iris()
    X = data.data[:, :2]
    y = data.target
    return train_test_split(X, y, test_size=0.25, random_state=seed, stratify=y)


def generate_classifier_comparison_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "classifier_comparison.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_penguin_detective_data()
    models = [
        ("k-NN (k=5)", make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5))),
        ("Gaussian NB", GaussianNB()),
        ("Logistic Reg", make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))),
        ("SVM (RBF)", make_pipeline(StandardScaler(), SVC(kernel="rbf", C=1.0))),
    ]

    x_min, x_max = X_tr[:, 0].min() - 0.5, X_tr[:, 0].max() + 0.5
    y_min, y_max = X_tr[:, 1].min() - 0.5, X_tr[:, 1].max() + 0.5
    xx, yy = np.meshgrid(np.linspace(x_min, x_max, 120), np.linspace(y_min, y_max, 120))
    grid = np.column_stack([xx.ravel(), yy.ravel()])

    fig, axes = plt.subplots(1, 4, figsize=(15, 3.6), sharex=True, sharey=True)
    for ax, (name, clf) in zip(axes, models):
        clf.fit(X_tr, y_tr)
        acc = accuracy_score(y_te, clf.predict(X_te))
        zz = clf.predict(grid).reshape(xx.shape)
        ax.contourf(xx, yy, zz, alpha=0.28, cmap="viridis")
        ax.scatter(X_te[:, 0], X_te[:, 1], c=y_te, edgecolor="k", s=25, cmap="viridis")
        ax.set_title(f"{name}\nTest Acc: {acc:.2f}")
        ax.set_xlabel("Feature 1")
    axes[0].set_ylabel("Feature 2")

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_classifier_comparison_plot()
    print(f"Saved plot to {p}")
