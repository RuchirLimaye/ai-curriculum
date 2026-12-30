"""Track B: sklearn GaussianMixture density contours + generated samples."""
from pathlib import Path
import numpy as np
from sklearn.mixture import GaussianMixture


def make_three_blobs(n: int = 300, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    centers = np.array([[-2.5, -1.5], [2.5, -1.0], [0.0, 2.5]])
    pts = [rng.normal(loc=c, scale=0.55, size=(n // 3, 2)) for c in centers]
    return np.vstack(pts)


def fit_sklearn_gmm(X: np.ndarray, k: int = 3) -> tuple[GaussianMixture, np.ndarray]:
    gm = GaussianMixture(n_components=k, covariance_type="diag", random_state=42)
    gm.fit(X)
    samples, _ = gm.sample(200)
    return gm, samples


def generate_gmm_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "gmm_sampling.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X = make_three_blobs()
    gm, samples = fit_sklearn_gmm(X)
    xx, yy = np.meshgrid(np.linspace(-5, 5, 100), np.linspace(-4, 5, 100))
    zz = gm.score_samples(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    axes[0].contourf(xx, yy, np.exp(zz), levels=15, cmap="Blues")
    axes[0].scatter(X[:, 0], X[:, 1], s=14, c="black", alpha=0.6)
    axes[0].set_title("Learned Density P(x) + Real Data")

    axes[1].scatter(samples[:, 0], samples[:, 1], s=18, c="tab:orange", alpha=0.75)
    axes[1].set_xlim(-5, 5)
    axes[1].set_ylim(-4, 5)
    axes[1].set_title("Ancestral Samples x ~ P_theta(x)")

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_gmm_plot()
    print(f"Saved plot to {p}")
