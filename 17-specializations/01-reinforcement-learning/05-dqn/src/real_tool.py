"""Track B: PyTorch DQN with Replay Buffer & Target Network on CartPole (Arcade A7)."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from src.scratch import CartPoleEnv, ReplayBuffer


class QNet(nn.Module):
    def __init__(self, obs_dim: int = 4, n_actions: int = 2):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, n_actions),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def train_dqn_cartpole(episodes: int = 120, seed: int = 42):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    env = CartPoleEnv(seed=seed)
    q_net = QNet()
    target_net = QNet()
    target_net.load_state_dict(q_net.state_dict())

    opt = torch.optim.Adam(q_net.parameters(), lr=2e-3)
    loss_fn = nn.SmoothL1Loss()
    buf = ReplayBuffer(capacity=4000, seed=seed)

    returns = []
    eps = 1.0
    for ep in range(episodes):
        s = env.reset()
        ep_ret = 0.0
        done = False
        while not done:
            if rng.random() < eps:
                a = int(rng.integers(2))
            else:
                with torch.no_grad():
                    a = int(q_net(torch.tensor(s).unsqueeze(0)).argmax(dim=1).item())
            ns, r, done = env.step(a)
            buf.push(s, a, r, ns, done)
            s = ns
            ep_ret += r

            if len(buf) >= 64:
                bs, ba, br, bns, bd = buf.sample(64)
                q_vals = q_net(torch.tensor(bs)).gather(1, torch.tensor(ba).unsqueeze(1)).squeeze(1)
                with torch.no_grad():
                    max_next = target_net(torch.tensor(bns)).max(dim=1).values
                    targets = torch.tensor(br) + 0.99 * (1.0 - torch.tensor(bd)) * max_next
                loss = loss_fn(q_vals, targets)
                opt.zero_grad()
                loss.backward()
                opt.step()

        eps = max(0.05, eps * 0.96)
        if (ep + 1) % 10 == 0:
            target_net.load_state_dict(q_net.state_dict())
        returns.append(ep_ret)
    return q_net, returns


def generate_dqn_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "dqn_cartpole.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    _, returns = train_dqn_cartpole(episodes=120)
    ma = np.convolve(returns, np.ones(10) / 10, mode="valid")

    fig, ax = plt.subplots(figsize=(8.0, 4.2))
    ax.plot(returns, alpha=0.4, color="tab:blue", label="Episode Return")
    ax.plot(range(9, len(returns)), ma, color="tab:blue", linewidth=2, label="10-ep Moving Avg")
    ax.set_xlabel("Episode")
    ax.set_ylabel("Return (max 200)")
    ax.set_title("Arcade A7: PyTorch DQN on CartPole")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_dqn_plot()
    print(f"Saved plot to {p}")
