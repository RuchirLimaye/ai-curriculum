"""Track B: Q-learning vs SARSA online return comparison on CliffWalking."""
from pathlib import Path
import numpy as np
from src.scratch import train_q_learning, train_sarsa


def compare_q_and_sarsa(episodes: int = 300, n_seeds: int = 12):
    q_rets = np.mean([train_q_learning(episodes=episodes, seed=s)[1] for s in range(n_seeds)], axis=0)
    s_rets = np.mean([train_sarsa(episodes=episodes, seed=s)[1] for s in range(n_seeds)], axis=0)
    return q_rets, s_rets


def generate_cliff_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "cliff_q_vs_sarsa.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    q_rets, s_rets = compare_q_and_sarsa()
    smooth = lambda x: np.convolve(x, np.ones(10) / 10, mode="valid")

    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    ax.plot(smooth(s_rets), label="SARSA (On-Policy: Safe Detour)", color="tab:blue", linewidth=2)
    ax.plot(smooth(q_rets), label="Q-Learning (Off-Policy: Cliff Edge)", color="tab:red", linewidth=2)
    ax.set_xlabel("Episode")
    ax.set_ylabel("Smoothed Return")
    ax.set_title("CliffWalking: SARSA vs. Q-Learning During eps-Greedy Training")
    ax.set_ylim(-120, 0)
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_cliff_plot()
    print(f"Saved plot to {p}")
