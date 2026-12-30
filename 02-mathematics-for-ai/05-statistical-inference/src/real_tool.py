"""Track B: Compare scratch stats & Ridge with SciPy/sklearn and plot CLT + MAP shrinkage."""
from pathlib import Path
import numpy as np
from scipy import stats
from sklearn.linear_model import Ridge


def scipy_welch_t(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    res = stats.ttest_ind(a, b, equal_var=False)
    return float(res.statistic), float(res.pvalue)


def sklearn_ridge_fit(X: np.ndarray, y: np.ndarray, lam: float = 1.0) -> np.ndarray:
    model = Ridge(alpha=lam, fit_intercept=False)
    model.fit(X, y)
    return model.coef_


def generate_inference_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .scratch import ridge_map_fit

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "clt_and_bias_variance.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rng = np.random.default_rng(42)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))

    # Panel 1: CLT on Uniform(0, 1) sample means
    for n, color in [(1, "tab:gray"), (5, "tab:blue"), (30, "tab:green")]:
        means = rng.uniform(0.0, 1.0, size=(2000, n)).mean(axis=1)
        axes[0].hist(means, bins=30, density=True, alpha=0.45, color=color, label=f"n={n}")
    axes[0].set_title("Central Limit Theorem (Uniform(0,1) Means)")
    axes[0].set_xlabel("Sample Mean")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    # Panel 2: MLE (lam=0) vs MAP/Ridge weight norm shrinkage
    X = rng.normal(size=(40, 6))
    w_true = np.array([2.0, -1.5, 0.8, 0.0, 0.0, 0.0])
    y = X @ w_true + 0.8 * rng.normal(size=40)
    lams = np.logspace(-2, 2.5, 25)
    norms = [np.linalg.norm(ridge_map_fit(X, y, lam=l)) for l in lams]
    axes[1].semilogx(lams, norms, "o-", color="tab:purple", markersize=4)
    axes[1].axhline(np.linalg.norm(w_true), linestyle="--", color="black", label="True ||w||")
    axes[1].set_xlabel("Prior Precision / Ridge lambda (log)")
    axes[1].set_ylabel("||w_MAP||_2")
    axes[1].set_title("MAP (Gaussian Prior) Shrinks Weights")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_inference_plot()
    print(f"Saved plot to {p}")
