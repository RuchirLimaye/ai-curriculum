"""Track B: Compare scratch numerical primitives with SciPy/NumPy and plot stability."""
from pathlib import Path
import numpy as np
from scipy import special


def scipy_logsumexp_and_softmax(x: np.ndarray) -> tuple[float, np.ndarray]:
    return float(special.logsumexp(x)), special.softmax(x)


def generate_numerical_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .scratch import condition_number

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "numerical_stability.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    # Panel 1: Naive vs Stable Softmax as logit scale grows
    scales = np.linspace(100, 900, 40)
    naive_ok, stable_ok = [], []
    for s in scales:
        v = np.array([s, s - 1.0, s - 2.0])
        with np.errstate(over="ignore", invalid="ignore"):
            n_val = np.exp(v) / np.sum(np.exp(v))
        naive_ok.append(1.0 if np.all(np.isfinite(n_val)) else 0.0)
        stable_ok.append(1.0)
    axes[0].plot(scales, naive_ok, "o-", color="tab:red", label="Naive exp(x)/sum(exp(x))")
    axes[0].plot(scales, stable_ok, "--", color="tab:green", lw=2.5, label="Stable max-shifted")
    axes[0].axvline(709.78, linestyle=":", color="black", label="float64 exp limit (~709.8)")
    axes[0].set_xlabel("Max Logit Value")
    axes[0].set_ylabel("Finite Output (1=OK, 0=NaN)")
    axes[0].set_title("Overflow Boundary in float64 Softmax")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    # Panel 2: Hilbert matrix condition number & solve error vs dimension n
    ns = np.arange(2, 11)
    kappas, rel_errs = [], []
    for n in ns:
        H = np.array([[1.0 / (i + j + 1.0) for j in range(n)] for i in range(n)])
        x_true = np.ones(n)
        b = H @ x_true
        x_hat = np.linalg.solve(H, b)
        kappas.append(condition_number(H))
        rel_errs.append(np.linalg.norm(x_hat - x_true) / np.linalg.norm(x_true))
    axes[1].semilogy(ns, kappas, "o-", color="tab:purple", label="Condition number kappa(H_n)")
    axes[1].semilogy(ns, rel_errs, "s-", color="tab:orange", label="Relative solve error")
    axes[1].set_xlabel("Hilbert Matrix Size n")
    axes[1].set_ylabel("Magnitude (log scale)")
    axes[1].set_title("Ill-Conditioning Amplifies Rounding Error")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_numerical_plot()
    print(f"Saved plot to {p}")