"""Track B: Value Iteration heatmap, optimal policy arrows, and contraction plot."""
from pathlib import Path
import numpy as np
from src.scratch import build_gridworld_mdp, value_iteration


def generate_dp_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "value_iteration.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    P, R = build_gridworld_mdp(size=4, wall=(1, 1), goal=(3, 3), slip=0.2)
    V, pi, deltas = value_iteration(P, R, gamma=0.9)
    V_grid = V.reshape(4, 4)
    arrows = {0: "^", 1: ">", 2: "v", 3: "<"}

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    im = axes[0].imshow(V_grid, cmap="YlGn")
    for r in range(4):
        for c in range(4):
            s = r * 4 + c
            txt = "WALL" if (r, c) == (1, 1) else ("GOAL" if (r, c) == (3, 3) else f"{V_grid[r, c]:.1f}\n{arrows[int(pi[s])]}")
            axes[0].text(c, r, txt, ha="center", va="center", fontsize=9, fontweight="bold")
    axes[0].set_title("Optimal Value V*(s) & Policy (slip=0.2)")
    fig.colorbar(im, ax=axes[0])

    axes[1].semilogy(deltas, color="tab:blue", linewidth=2)
    axes[1].set_xlabel("Sweep")
    axes[1].set_ylabel("||V_{k+1} - V_k||_inf (log)")
    axes[1].set_title("Bellman Contraction Convergence")
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_dp_plot()
    print(f"Saved plot to {p}")
