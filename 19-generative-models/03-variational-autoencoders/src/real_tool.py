"""Track B: PyTorch 2D-latent VAE on 8x8 digits + Arcade A6 latent walk plot."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from sklearn.datasets import load_digits


class VAE2D(nn.Module):
    def __init__(self, in_dim: int = 64, latent_dim: int = 2):
        super().__init__()
        self.enc = nn.Sequential(nn.Linear(in_dim, 32), nn.ReLU())
        self.fc_mu = nn.Linear(32, latent_dim)
        self.fc_logvar = nn.Linear(32, latent_dim)
        self.dec = nn.Sequential(nn.Linear(latent_dim, 32), nn.ReLU(), nn.Linear(32, in_dim), nn.Sigmoid())

    def encode(self, x: torch.Tensor):
        h = self.enc(x)
        return self.fc_mu(h), self.fc_logvar(h)

    def reparameterize(self, mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
        std = torch.exp(0.5 * logvar)
        return mu + std * torch.randn_like(std)

    def forward(self, x: torch.Tensor):
        mu, logvar = self.encode(x)
        z = self.reparameterize(mu, logvar)
        return self.dec(z), mu, logvar


def vae_loss_fn(x: torch.Tensor, recon: torch.Tensor, mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
    recon_loss = torch.sum((x - recon) ** 2, dim=-1).mean()
    kl = (-0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp(), dim=-1)).mean()
    return recon_loss + 0.2 * kl


def train_torch_vae(epochs: int = 60):
    torch.manual_seed(42)
    digits = load_digits()
    X = digits.data[:500].astype(np.float32) / 16.0
    X_t = torch.tensor(X)
    model = VAE2D(64, 2)
    opt = torch.optim.Adam(model.parameters(), lr=0.01)

    losses = []
    for _ in range(epochs):
        opt.zero_grad()
        recon, mu, logvar = model(X_t)
        loss = vae_loss_fn(X_t, recon, mu, logvar)
        loss.backward()
        opt.step()
        losses.append(float(loss.item()))
    return model, losses


def generate_latent_walk_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "vae_latent_walk.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    model, _ = train_torch_vae()
    n_grid = 10
    grid_vals = np.linspace(-2.0, 2.0, n_grid)
    canvas = np.zeros((n_grid * 8, n_grid * 8))
    model.eval()
    with torch.no_grad():
        for i, y in enumerate(reversed(grid_vals)):
            for j, x in enumerate(grid_vals):
                z = torch.tensor([[x, y]], dtype=torch.float32)
                img = model.dec(z).numpy().reshape(8, 8)
                canvas[i * 8 : (i + 1) * 8, j * 8 : (j + 1) * 8] = img

    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.imshow(canvas, cmap="gray")
    ax.set_title("Arcade A6: 2D VAE Latent Space Walk [-2, 2]^2")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_latent_walk_plot()
    print(f"Saved plot to {p}")
