"""Track B: PyTorch 2D Ring GAN + mode collapse demonstration."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn


def sample_ring(n: int = 256, radius: float = 2.0, noise: float = 0.08, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    theta = rng.uniform(0, 2 * np.pi, size=n)
    pts = np.stack([radius * np.cos(theta), radius * np.sin(theta)], axis=1)
    return (pts + rng.normal(0, noise, size=pts.shape)).astype(np.float32)


def train_ring_gan(steps: int = 350, mode_collapse: bool = False):
    torch.manual_seed(42)
    G = nn.Sequential(nn.Linear(2, 32), nn.LeakyReLU(0.2), nn.Linear(32, 32), nn.LeakyReLU(0.2), nn.Linear(32, 2))
    D = nn.Sequential(nn.Linear(2, 32), nn.LeakyReLU(0.2), nn.Linear(32, 32), nn.LeakyReLU(0.2), nn.Linear(32, 1))
    opt_g = torch.optim.Adam(G.parameters(), lr=0.01 if mode_collapse else 0.003)
    opt_d = torch.optim.Adam(D.parameters(), lr=0.0005 if mode_collapse else 0.003)
    bce = nn.BCEWithLogitsLoss()

    real = torch.tensor(sample_ring(256))
    d_losses, g_losses = [], []
    for _ in range(steps):
        z = torch.randn(128, 2)
        fake = G(z).detach()
        opt_d.zero_grad()
        loss_d = bce(D(real), torch.ones(len(real), 1)) + bce(D(fake), torch.zeros(len(fake), 1))
        loss_d.backward()
        opt_d.step()

        g_steps = 4 if mode_collapse else 1
        for _ in range(g_steps):
            z = torch.randn(128, 2)
            opt_g.zero_grad()
            loss_g = bce(D(G(z)), torch.ones(128, 1))
            loss_g.backward()
            opt_g.step()

        d_losses.append(float(loss_d.item()))
        g_losses.append(float(loss_g.item()))

    with torch.no_grad():
        samples = G(torch.randn(256, 2)).numpy()
    return samples, d_losses, g_losses


def generate_gan_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "gan_ring.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    real = sample_ring(256)
    good_samples, _, _ = train_ring_gan(steps=300, mode_collapse=False)
    bad_samples, _, _ = train_ring_gan(steps=200, mode_collapse=True)

    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    axes[0].scatter(real[:, 0], real[:, 1], s=14, c="black", alpha=0.6)
    axes[0].set_title("Real 2D Ring Data")
    axes[1].scatter(good_samples[:, 0], good_samples[:, 1], s=14, c="tab:blue", alpha=0.7)
    axes[1].set_title("Balanced GAN Samples")
    axes[2].scatter(bad_samples[:, 0], bad_samples[:, 1], s=14, c="tab:red", alpha=0.7)
    axes[2].set_title("Unbalanced GAN (Mode Collapse)")
    for ax in axes:
        ax.set_xlim(-3.2, 3.2)
        ax.set_ylim(-3.2, 3.2)
        ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_gan_plot()
    print(f"Saved plot to {p}")
