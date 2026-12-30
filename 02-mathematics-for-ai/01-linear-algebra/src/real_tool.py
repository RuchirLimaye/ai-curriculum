"""Track B: Compare scratch PCA with scikit-learn and plot linear transforms + PCA."""
from pathlib import Path
import numpy as np
from sklearn.decomposition import PCA


def run_sklearn_pca(X: np.ndarray, k: int = 2) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    pca = PCA(n_components=k)
    projected = pca.fit_transform(X)
    return projected, pca.components_, pca.explained_variance_


def generate_linear_algebra_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .scratch import pca_scratch

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "svd_transform_and_pca.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Panel 1: Unit circle transformed by symmetric matrix A with eigenvectors
    A = np.array([[2.0, 0.8], [0.8, 1.2]])
    theta = np.linspace(0, 2 * np.pi, 200)
    circle = np.vstack([np.cos(theta), np.sin(theta)])
    ellipse = A @ circle
    eigvals, eigvecs = np.linalg.eigh(A)

    # Panel 2: Correlated 2D data and PCA directions
    rng = np.random.default_rng(42)
    z = rng.normal(0, 1, size=(150, 2))
    X = z @ np.array([[2.0, 1.2], [0.3, 0.6]]) + np.array([3.0, -1.0])
    _, comps, var = pca_scratch(X, k=2)
    mean = X.mean(axis=0)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    axes[0].plot(circle[0], circle[1], "--", color="gray", label="Unit circle")
    axes[0].plot(ellipse[0], ellipse[1], color="tab:blue", label="A * circle")
    for val, vec, c in zip(eigvals, eigvecs.T, ["tab:red", "tab:green"]):
        axes[0].arrow(0, 0, val * vec[0], val * vec[1], head_width=0.12, color=c, lw=2,
                      label=f"eigvec (lambda={val:.2f})")
    axes[0].set_aspect("equal")
    axes[0].set_title("Matrix A Stretches Along Eigenvectors")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    axes[1].scatter(X[:, 0], X[:, 1], alpha=0.5, s=20, color="tab:purple")
    for i, (comp, v, c) in enumerate(zip(comps, var, ["tab:red", "tab:orange"])):
        scale = 2.0 * np.sqrt(v)
        axes[1].arrow(mean[0], mean[1], scale * comp[0], scale * comp[1],
                      head_width=0.18, color=c, lw=2.5, label=f"PC{i+1} (var={v:.2f})")
    axes[1].set_aspect("equal")
    axes[1].set_title("PCA Finds Orthogonal Variance Axes")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_linear_algebra_plot()
    print(f"Saved plot to {p}")
