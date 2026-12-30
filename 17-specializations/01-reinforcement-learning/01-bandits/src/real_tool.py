"""Track B: Multi-seed regret comparison of Greedy, eps-Greedy, and UCB1."""
from pathlib import Path
import numpy as np
from src.scratch import run_epsilon_greedy, run_ucb1


def benchmark_bandits(steps: int = 600, n_seeds: int = 25):
    means = np.array([0.2, 0.5, 1.3, 0.8, -0.1])
    greedy_r = np.mean([run_epsilon_greedy(means, steps, eps=0.0, seed=s)[1] for s in range(n_seeds)], axis=0)
    eps_r = np.mean([run_epsilon_greedy(means, steps, eps=0.1, seed=s)[1] for s in range(n_seeds)], axis=0)
    ucb_r = np.mean([run_ucb1(means, steps, c=1.4, seed=s)[1] for s in range(n_seeds)], axis=0)
    return greedy_r, eps_r, ucb_r


def generate_bandit_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "bandit_regret.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    greedy_r, eps_r, ucb_r = benchmark_bandits()
    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    ax.plot(greedy_r, label="Greedy (eps=0.0)", color="tab:red", linestyle="--")
    ax.plot(eps_r, label="eps-Greedy (eps=0.1)", color="tab:orange")
    ax.plot(ucb_r, label="UCB1 (c=1.4)", color="tab:blue", linewidth=2)
    ax.set_xlabel("Step t")
    ax.set_ylabel("Cumulative Regret")
    ax.set_title("Multi-Armed Bandit Regret (25-seed mean)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_bandit_plot()
    print(f"Saved plot to {p}")
