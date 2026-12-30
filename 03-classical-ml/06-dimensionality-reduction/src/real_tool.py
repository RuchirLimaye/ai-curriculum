"""Track B: PCA vs t-SNE and explained variance on sklearn digits."""
from pathlib import Path
import numpy as np
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


def load_digits_split(seed: int = 42):
    digits = load_digits()
    return train_test_split(
        digits.data, digits.target, test_size=0.25, random_state=seed, stratify=digits.target
    )


def generate_dr_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "pca_vs_tsne.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    digits = load_digits()
    X_s = StandardScaler().fit_transform(digits.data[:600])
    y = digits.target[:600]

    pca_full = PCA().fit(X_s)
    cum_var = np.cumsum(pca_full.explained_variance_ratio_)
    X_pca2 = PCA(n_components=2, random_state=42).fit_transform(X_s)
    X_tsne = TSNE(n_components=2, perplexity=30, random_state=42).fit_transform(X_s)

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.9))
    axes[0].plot(range(1, len(cum_var) + 1), cum_var, "-")
    axes[0].axhline(0.95, color="r", linestyle="--", label="95% variance")
    axes[0].set_xlabel("Number of Components")
    axes[0].set_ylabel("Cumulative Explained Variance")
    axes[0].set_title("PCA Scree / Cumulative Variance")
    axes[0].legend()

    axes[1].scatter(X_pca2[:, 0], X_pca2[:, 1], c=y, cmap="tab10", s=14)
    axes[1].set_title("PCA (Linear 2D)")

    axes[2].scatter(X_tsne[:, 0], X_tsne[:, 1], c=y, cmap="tab10", s=14)
    axes[2].set_title("t-SNE (Non-linear 2D)")

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_dr_plot()
    print(f"Saved plot to {p}")
