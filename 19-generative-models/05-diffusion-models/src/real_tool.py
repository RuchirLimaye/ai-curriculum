"""Track B: PyTorch 2D DDPM on Two-Moons + forward/reverse visualization."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from sklearn.datasets import make_moons
from src.scratch import make_noise_schedule


class TimeMLP(nn.Module):
    def __init__(self, T: int = 40, hidden: int = 64):
        super().__init__()
        self.t_emb = nn.Embedding(T, 16)
        self.net = nn.Sequential(
            nn.Linear(2 + 16, hidden),
            nn.SiLU(),
            nn.Linear(hidden, hidden),
            nn.SiLU(),
            nn.Linear(hidden, 2),
        )

    def forward(self, x: torch.Tensor, t: torch.Tensor) -> torch.Tensor:
        return self.net(torch.cat([x, self.t_emb(t)], dim=-1))


def train_2d_ddpm(T: int = 40, steps: int = 350):
    torch.manual_seed(42)
    X_np, _ = make_moons(n_samples=300, noise=0.06, random_state=42)
    X_np = (X_np - X_np.mean(axis=0)) / X_np.std(axis=0)
    X0 = torch.tensor(X_np, dtype=torch.float32)

    betas_np, alphas_np, ab_np = make_noise_schedule(T=T, beta_start=1e-3, beta_end=0.18)
    betas = torch.tensor(betas_np, dtype=torch.float32)
    alphas = torch.tensor(alphas_np, dtype=torch.float32)
    ab = torch.tensor(ab_np, dtype=torch.float32)

    model = TimeMLP(T=T)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    losses = []
    for _ in range(steps):
        idx = torch.randint(0, len(X0), (128,))
        x0 = X0[idx]
        t = torch.randint(0, T, (128,))
        eps = torch.randn_like(x0)
        ab_t = ab[t].unsqueeze(1)
        x_t = torch.sqrt(ab_t) * x0 + torch.sqrt(1.0 - ab_t) * eps

        opt.zero_grad()
        eps_pred = model(x_t, t)
        loss = torch.mean((eps - eps_pred) ** 2)
        loss.backward()
        opt.step()
        losses.append(float(loss.item()))

    # Sample reverse trajectory
    x = torch.randn(300, 2)
    snapshots = {T - 1: x.numpy().copy()}
    model.eval()
    with torch.no_grad():
        for t_idx in reversed(range(T)):
            t_vec = torch.full((len(x),), t_idx, dtype=torch.long)
            eps_hat = model(x, t_vec)
            mean = (1.0 / torch.sqrt(alphas[t_idx])) * (
                x - (betas[t_idx] / torch.sqrt(1.0 - ab[t_idx])) * eps_hat
            )
            x = mean + (torch.sqrt(betas[t_idx]) * torch.randn_like(x) if t_idx > 0 else 0.0)
            if t_idx in (T // 2, 0):
                snapshots[t_idx] = x.numpy().copy()

    return X_np, snapshots, losses


def generate_ddpm_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "ddpm_2d.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X0, snaps, _ = train_2d_ddpm()
    keys = sorted(snaps.keys(), reverse=True)
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.2))
    axes[0].scatter(X0[:, 0], X0[:, 1], s=10, c="black", alpha=0.6)
    axes[0].set_title("Real Data x_0")
    for idx, k in enumerate(keys, start=1):
        pts = snaps[k]
        axes[idx].scatter(pts[:, 0], pts[:, 1], s=10, c="tab:purple", alpha=0.65)
        axes[idx].set_title(f"Reverse Step t={k}")
    for ax in axes:
        ax.set_xlim(-3, 3)
        ax.set_ylim(-3, 3)
        ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_ddpm_plot()
    print(f"Saved plot to {p}")
