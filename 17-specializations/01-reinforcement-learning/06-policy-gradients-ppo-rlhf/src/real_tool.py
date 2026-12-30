"""Track B: PyTorch REINFORCE with baseline on CartPole + PPO clip visualization."""
import math
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn


class SimpleCartPole:
    def __init__(self, seed: int = 42):
        self.rng = np.random.default_rng(seed)
        self.state = np.zeros(4, dtype=np.float32)
        self.steps = 0

    def reset(self) -> np.ndarray:
        self.state = self.rng.uniform(-0.05, 0.05, size=4).astype(np.float32)
        self.steps = 0
        return self.state.copy()

    def step(self, action: int):
        x, xd, th, thd = [float(v) for v in self.state]
        f = 10.0 if action == 1 else -10.0
        c, s = math.cos(th), math.sin(th)
        tmp = (f + 0.05 * thd ** 2 * s) / 1.1
        th_acc = (9.8 * s - c * tmp) / (0.5 * (4.0 / 3.0 - 0.1 * c ** 2 / 1.1))
        x_acc = tmp - 0.05 * th_acc * c / 1.1
        x += 0.02 * xd; xd += 0.02 * x_acc
        th += 0.02 * thd; thd += 0.02 * th_acc
        self.state = np.array([x, xd, th, thd], dtype=np.float32)
        self.steps += 1
        done = abs(x) > 2.4 or abs(th) > (12 * math.pi / 180) or self.steps >= 200
        return self.state.copy(), 1.0, done


def train_reinforce_cartpole(episodes: int = 200, seed: int = 42):
    torch.manual_seed(seed)
    env = SimpleCartPole(seed=seed)
    policy = nn.Sequential(nn.Linear(4, 64), nn.Tanh(), nn.Linear(64, 2))
    opt = torch.optim.Adam(policy.parameters(), lr=0.005)

    returns = []
    batch_ep = []
    baseline = 20.0
    for ep in range(episodes):
        s = env.reset()
        log_probs, rewards = [], []
        done = False
        while not done:
            logits = policy(torch.tensor(s).unsqueeze(0))
            dist = torch.distributions.Categorical(logits=logits)
            a = dist.sample()
            log_probs.append(dist.log_prob(a))
            s, r, done = env.step(int(a.item()))
            rewards.append(r)

        G = []
        running = 0.0
        for r in reversed(rewards):
            running = r + 0.99 * running
            G.insert(0, running)
        G_t = torch.tensor(G, dtype=torch.float32)
        baseline = 0.95 * baseline + 0.05 * float(G_t.mean().item())
        adv = G_t - baseline
        batch_ep.append(-torch.sum(torch.stack(log_probs) * adv))

        if (ep + 1) % 5 == 0:
            opt.zero_grad()
            torch.stack(batch_ep).mean().backward()
            torch.nn.utils.clip_grad_norm_(policy.parameters(), 1.0)
            opt.step()
            batch_ep.clear()
        returns.append(sum(rewards))
    return policy, returns


def generate_ppo_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "ppo_policy_grad.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    _, returns = train_reinforce_cartpole(episodes=150)
    ma = np.convolve(returns, np.ones(10) / 10, mode="valid")
    ratios = np.linspace(0.5, 1.5, 100)
    l_pos = np.minimum(ratios * 1.0, np.clip(ratios, 0.8, 1.2) * 1.0)
    l_neg = np.minimum(ratios * -1.0, np.clip(ratios, 0.8, 1.2) * -1.0)

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
    axes[0].plot(returns, alpha=0.35, color="tab:green", label="Episode Return")
    axes[0].plot(range(9, len(returns)), ma, color="tab:green", linewidth=2, label="10-ep Moving Avg")
    axes[0].set_title("REINFORCE + Baseline on CartPole")
    axes[0].set_xlabel("Episode")
    axes[0].set_ylabel("Return")
    axes[0].legend()
    axes[0].grid(alpha=0.3)

    axes[1].plot(ratios, l_pos, label="Advantage A > 0", color="tab:blue", linewidth=2)
    axes[1].plot(ratios, l_neg, label="Advantage A < 0", color="tab:red", linewidth=2)
    axes[1].axvline(0.8, linestyle="--", color="gray", alpha=0.6)
    axes[1].axvline(1.2, linestyle="--", color="gray", alpha=0.6)
    axes[1].set_title("PPO Clipped Surrogate (eps=0.2)")
    axes[1].set_xlabel("Probability Ratio r_t(theta)")
    axes[1].legend()
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_ppo_plot()
    print(f"Saved plot to {p}")
