"""Track B: Empirical Bias-Variance decomposition with sklearn Polynomial Ridge."""
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from src.scratch import empirical_bias_variance_decomposition


def true_sin_fn(x: np.ndarray) -> np.ndarray:
    return np.sin(x)


def generate_bv_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "bias_variance_decomposition.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    x_eval = np.linspace(-2.5, 2.5, 40)
    degrees = [1, 2, 3, 5, 7, 9]
    biases, variances, totals = [], [], []
    for deg in degrees:
        def _fp(x_tr, y_tr, x_ev, d=deg):
            pipe = make_pipeline(PolynomialFeatures(d), StandardScaler(), Ridge(alpha=1e-3))
            pipe.fit(x_tr.reshape(-1, 1), y_tr)
            return pipe.predict(x_ev.reshape(-1, 1))

        b2, var, _, tot = empirical_bias_variance_decomposition(
            _fp, x_eval, true_sin_fn, n_trials=60, n_samples=30, noise_std=0.25, seed=42
        )
        biases.append(b2)
        variances.append(var)
        totals.append(tot)

    fig, ax = plt.subplots(figsize=(7.5, 4.3))
    ax.plot(degrees, biases, "o-", label="Bias^2")
    ax.plot(degrees, variances, "s-", label="Variance")
    ax.plot(degrees, totals, "^--", label="Total MSE")
    ax.set_xlabel("Polynomial Degree")
    ax.set_ylabel("Error")
    ax.set_title("Empirical Bias-Variance Decomposition (y = sin(x) + noise)")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_bv_plot()
    print(f"Saved plot to {p}")
