"""Track B: Compare scratch probability with SciPy and plot Bayesian belief updating."""
from pathlib import Path
import numpy as np
from scipy import stats


def scipy_gaussian_pdf(x: np.ndarray | float, mu: float = 0.0, sigma: float = 1.0) -> np.ndarray | float:
    return stats.norm.pdf(x, loc=mu, scale=sigma)


def scipy_beta_posterior_grid(heads: int, tails: int, n_grid: int = 101) -> tuple[np.ndarray, np.ndarray]:
    theta = np.linspace(0.0, 1.0, n_grid)
    pdf = stats.beta.pdf(theta, a=1 + heads, b=1 + tails)
    return theta, pdf / np.sum(pdf)


def generate_probability_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .scratch import bayesian_coin_grid

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "bayesian_updating.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    stages = [(0, 0, "Prior (0 flips)", "gray"), (2, 1, "After 3 flips (2H, 1T)", "tab:blue"),
              (14, 6, "After 20 flips (14H, 6T)", "tab:orange"), (70, 30, "After 100 flips (70H, 30T)", "tab:green")]
    for h, t, label, color in stages:
        theta, post = bayesian_coin_grid(h, t, n_grid=201)
        ax.plot(theta, post * 200.0, label=label, color=color, lw=2)
    ax.axvline(0.7, linestyle="--", color="black", alpha=0.7, label="True bias p=0.7")
    ax.set_xlabel("Coin Bias theta")
    ax.set_ylabel("Posterior Density")
    ax.set_title("Bayesian Updating Concentrates Belief Around True Parameter")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_probability_plot()
    print(f"Saved plot to {p}")
