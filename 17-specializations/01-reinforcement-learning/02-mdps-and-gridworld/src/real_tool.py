"""Track B: GridWorld rollout & discount factor gamma sensitivity plot."""
from pathlib import Path
import numpy as np
from src.scratch import GridWorld, discounted_return


def rollout_policy(env: GridWorld, policy_fn, max_steps: int = 40):
    s = env.reset()
    rewards = []
    traj = [s]
    for _ in range(max_steps):
        s, r, done = env.step(policy_fn(s))
        rewards.append(r)
        traj.append(s)
        if done:
            break
    return traj, rewards


def generate_gridworld_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "gridworld_gamma.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    env = GridWorld()
    optimal_policy = lambda s: 1 if s[1] < 3 and (s[0], s[1] + 1) != env.wall else 2
    _, opt_rewards = rollout_policy(env, optimal_policy)

    rng = np.random.default_rng(42)
    _, rand_rewards = rollout_policy(env, lambda _: int(rng.integers(4)))

    gammas = np.linspace(0.0, 0.99, 30)
    opt_g = [discounted_return(opt_rewards, g) for g in gammas]
    rand_g = [discounted_return(rand_rewards, g) for g in gammas]

    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    ax.plot(gammas, opt_g, label="Optimal Path Return G_0", color="tab:green", linewidth=2)
    ax.plot(gammas, rand_g, label="Random Walk Return G_0", color="tab:red", linestyle="--")
    ax.set_xlabel("Discount Factor gamma")
    ax.set_ylabel("Discounted Return G_0")
    ax.set_title("Effect of Discount Factor gamma on GridWorld Return")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_gridworld_plot()
    print(f"Saved plot to {p}")
