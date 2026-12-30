"""Track B: Compare scratch backprop & Hessian with PyTorch autograd and plot gradient/saddle."""
from pathlib import Path
import numpy as np
import torch


def run_torch_two_layer(
    X: np.ndarray, y: np.ndarray, W1: np.ndarray, b1: np.ndarray, W2: np.ndarray, b2: np.ndarray
) -> tuple[float, dict[str, np.ndarray]]:
    tX = torch.tensor(X, dtype=torch.float64)
    ty = torch.tensor(y, dtype=torch.float64)
    tW1 = torch.tensor(W1, dtype=torch.float64, requires_grad=True)
    tb1 = torch.tensor(b1, dtype=torch.float64, requires_grad=True)
    tW2 = torch.tensor(W2, dtype=torch.float64, requires_grad=True)
    tb2 = torch.tensor(b2, dtype=torch.float64, requires_grad=True)

    A1 = torch.relu(tX @ tW1 + tb1)
    y_hat = A1 @ tW2 + tb2
    loss = 0.5 * torch.mean((y_hat - ty) ** 2)
    loss.backward()
    return float(loss.item()), {
        "dW1": tW1.grad.numpy().copy(),
        "db1": tb1.grad.numpy().copy(),
        "dW2": tW2.grad.numpy().copy(),
        "db2": tb2.grad.numpy().copy(),
    }


def generate_multivariable_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "gradient_field_and_saddle.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    xs = np.linspace(-2.5, 2.5, 100)
    ys = np.linspace(-2.5, 2.5, 100)
    X, Y = np.meshgrid(xs, ys)
    gx_pts, gy_pts = np.meshgrid(np.linspace(-2.0, 2.0, 9), np.linspace(-2.0, 2.0, 9))

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3))
    # Panel 1: Bowl f = x^2 + 2y^2 with gradient arrows perpendicular to contours
    Z_bowl = X ** 2 + 2.0 * Y ** 2
    axes[0].contour(X, Y, Z_bowl, levels=12, cmap="viridis")
    axes[0].quiver(gx_pts, gy_pts, 2 * gx_pts, 4 * gy_pts, color="tab:red", alpha=0.8)
    axes[0].set_title("Gradient Field (Perpendicular to Contours)")
    axes[0].set_aspect("equal")

    # Panel 2: Saddle f = x^2 - y^2
    Z_saddle = X ** 2 - Y ** 2
    cs = axes[1].contourf(X, Y, Z_saddle, levels=16, cmap="coolwarm", alpha=0.8)
    axes[1].quiver(gx_pts, gy_pts, 2 * gx_pts, -2 * gy_pts, color="black", alpha=0.75)
    axes[1].plot(0, 0, "o", color="gold", markeredgecolor="black", markersize=9, label="Saddle (0,0)")
    fig.colorbar(cs, ax=axes[1], fraction=0.046)
    axes[1].set_title("Saddle Point: H = diag(2, -2)")
    axes[1].set_aspect("equal")
    axes[1].legend(fontsize=8)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_multivariable_plot()
    print(f"Saved plot to {p}")
