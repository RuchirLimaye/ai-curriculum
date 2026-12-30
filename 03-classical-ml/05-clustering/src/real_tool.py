"""Track B: KMeans vs DBSCAN on blobs and moons."""
from pathlib import Path
from sklearn.cluster import DBSCAN, KMeans
from sklearn.datasets import make_blobs, make_moons
from sklearn.metrics import adjusted_rand_score
from sklearn.preprocessing import StandardScaler


def load_moons_dataset(seed: int = 42):
    X, y = make_moons(n_samples=300, noise=0.06, random_state=seed)
    return X, y


def generate_clustering_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "kmeans_vs_dbscan.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_blobs, y_blobs = make_blobs(n_samples=300, centers=3, cluster_std=0.7, random_state=42)
    X_moons, y_moons = load_moons_dataset()
    X_moons_s = StandardScaler().fit_transform(X_moons)

    km_b = KMeans(n_clusters=3, n_init=10, random_state=42).fit_predict(X_blobs)
    km_m = KMeans(n_clusters=2, n_init=10, random_state=42).fit_predict(X_moons_s)
    db_m = DBSCAN(eps=0.3, min_samples=5).fit_predict(X_moons_s)

    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.8))
    axes[0].scatter(X_blobs[:, 0], X_blobs[:, 1], c=km_b, cmap="viridis", s=20)
    axes[0].set_title(f"KMeans on Blobs (ARI={adjusted_rand_score(y_blobs, km_b):.2f})")

    axes[1].scatter(X_moons_s[:, 0], X_moons_s[:, 1], c=km_m, cmap="viridis", s=20)
    axes[1].set_title(f"KMeans on Moons (ARI={adjusted_rand_score(y_moons, km_m):.2f})")

    axes[2].scatter(X_moons_s[:, 0], X_moons_s[:, 1], c=db_m, cmap="viridis", s=20)
    axes[2].set_title(f"DBSCAN on Moons (ARI={adjusted_rand_score(y_moons, db_m):.2f})")

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_clustering_plot()
    print(f"Saved plot to {p}")
