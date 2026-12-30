"""Track B: PyTorch Denoising Autoencoder on 8x8 sklearn digits."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from sklearn.datasets import load_digits


class DenoisingAE(nn.Module):
    def __init__(self, in_dim: int = 64, latent_dim: int = 12):
        super().__init__()
        self.encoder = nn.Sequential(nn.Linear(in_dim, 32), nn.ReLU(), nn.Linear(32, latent_dim))
        self.decoder = nn.Sequential(nn.Linear(latent_dim, 32), nn.ReLU(), nn.Linear(32, in_dim), nn.Sigmoid())

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.decoder(self.encoder(x))


def train_torch_dae(epochs: int = 120, noise_std: float = 0.25):
    torch.manual_seed(42)
    digits = load_digits()
    X = digits.data[:400].astype(np.float32) / 16.0
    X_t = torch.tensor(X)

    model = DenoisingAE(64, 16)
    opt = torch.optim.Adam(model.parameters(), lr=0.02)
    loss_fn = nn.MSELoss()

    losses = []
    for _ in range(epochs):
        noisy = torch.clamp(X_t + noise_std * torch.randn_like(X_t), 0.0, 1.0)
        opt.zero_grad()
        recon = model(noisy)
        loss = loss_fn(recon, X_t)
        loss.backward()
        opt.step()
        losses.append(float(loss.item()))
    return model, X_t, losses


def generate_dae_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "denoising_ae.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    model, X_t, _ = train_torch_dae()
    torch.manual_seed(0)
    sample = X_t[:4]
    noisy = torch.clamp(sample + 0.28 * torch.randn_like(sample), 0.0, 1.0)
    with torch.no_grad():
        recon = model(noisy)

    fig, axes = plt.subplots(3, 4, figsize=(7.5, 5.5))
    for i in range(4):
        axes[0, i].imshow(sample[i].numpy().reshape(8, 8), cmap="gray")
        axes[1, i].imshow(noisy[i].numpy().reshape(8, 8), cmap="gray")
        axes[2, i].imshow(recon[i].numpy().reshape(8, 8), cmap="gray")
        for r in range(3):
            axes[r, i].axis("off")
    axes[0, 0].set_title("Clean")
    axes[1, 0].set_title("Noisy")
    axes[2, 0].set_title("Denoised")
    fig.suptitle("PyTorch Denoising Autoencoder (8x8 Digits)")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_dae_plot()
    print(f"Saved plot to {p}")
