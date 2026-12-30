"""Track B: PyTorch MLP on XOR & 2D moons + decision boundary visualization."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn


def make_torch_mlp(W1: np.ndarray, b1: np.ndarray, W2: np.ndarray, b2: np.ndarray) -> nn.Sequential:
    """Create a PyTorch MLP initialized with exact weights for Track A == Track B checks."""
    net = nn.Sequential(nn.Linear(W1.shape[0], W1.shape[1]), nn.Tanh(), nn.Linear(W2.shape[0], W2.shape[1]))
    with torch.no_grad():
        net[0].weight.copy_(torch.tensor(W1.T, dtype=torch.float64))
        net[0].bias.copy_(torch.tensor(b1, dtype=torch.float64))
        net[2].weight.copy_(torch.tensor(W2.T, dtype=torch.float64))
        net[2].bias.copy_(torch.tensor(b2, dtype=torch.float64))
    return net.double()


def generate_xor_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.datasets import make_moons

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "xor_and_moons.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    torch.manual_seed(0)
    X_np, y_np = make_moons(n_samples=250, noise=0.18, random_state=42)
    X_t = torch.tensor(X_np, dtype=torch.float32)
    y_t = torch.tensor(y_np, dtype=torch.float32).unsqueeze(1)

    model = nn.Sequential(nn.Linear(2, 16), nn.Tanh(), nn.Linear(16, 16), nn.Tanh(), nn.Linear(16, 1))
    opt = torch.optim.Adam(model.parameters(), lr=0.05)
    loss_fn = nn.BCEWithLogitsLoss()
    losses = []
    for _ in range(250):
        opt.zero_grad()
        loss = loss_fn(model(X_t), y_t)
        loss.backward()
        opt.step()
        losses.append(float(loss.item()))

    xx, yy = np.meshgrid(np.linspace(-1.8, 2.8, 120), np.linspace(-1.2, 1.8, 120))
    grid = torch.tensor(np.c_[xx.ravel(), yy.ravel()], dtype=torch.float32)
    with torch.no_grad():
        zz = torch.sigmoid(model(grid)).numpy().reshape(xx.shape)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].contourf(xx, yy, zz, levels=20, cmap="RdBu", alpha=0.7)
    axes[0].scatter(X_np[:, 0], X_np[:, 1], c=y_np, cmap="RdBu", edgecolors="black", s=20)
    axes[0].set_title("PyTorch MLP Decision Boundary (2D Moons)")
    axes[1].plot(losses, color="tab:purple")
    axes[1].set_xlabel("Training Step")
    axes[1].set_ylabel("BCE Loss")
    axes[1].set_title("Watch the Network Learn")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_xor_plot()
    print(f"Saved plot to {p}")
