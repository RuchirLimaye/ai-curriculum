"""Track B: Compare 1D chain rule with PyTorch autograd and plot activation derivatives."""
from pathlib import Path
import numpy as np
import torch


def run_torch_1d_mlp(
    x: float, w1: float, b1: float, w2: float, b2: float, y_true: float
) -> tuple[float, dict[str, float]]:
    tw1 = torch.tensor(w1, dtype=torch.float64, requires_grad=True)
    tb1 = torch.tensor(b1, dtype=torch.float64, requires_grad=True)
    tw2 = torch.tensor(w2, dtype=torch.float64, requires_grad=True)
    tb2 = torch.tensor(b2, dtype=torch.float64, requires_grad=True)
    y_hat = tw2 * torch.sigmoid(tw1 * x + tb1) + tb2
    loss = 0.5 * (y_hat - y_true) ** 2
    loss.backward()
    return float(loss.item()), {
        "dw1": float(tw1.grad.item()),
        "db1": float(tb1.grad.item()),
        "dw2": float(tw2.grad.item()),
        "db2": float(tb2.grad.item()),
    }


def generate_calculus_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .scratch import sigmoid, sigmoid_grad, relu, relu_grad

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "activations_and_vanishing_grad.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    z = np.linspace(-6.0, 6.0, 300)
    depths = np.arange(1, 16)
    # Max sigmoid derivative is 0.25, so L layers shrink gradient by at least 0.25^L
    vanishing_max = 0.25 ** depths
    vanishing_sat = (sigmoid_grad(3.0)) ** depths

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].plot(z, sigmoid(z), label="sigmoid(z)", color="tab:blue")
    axes[0].plot(z, sigmoid_grad(z), "--", label="sigmoid'(z) (max 0.25)", color="tab:cyan")
    axes[0].plot(z, relu(z), label="ReLU(z)", color="tab:orange")
    axes[0].plot(z, relu_grad(z), "--", label="ReLU'(z)", color="tab:red")
    axes[0].set_ylim(-0.2, 3.0)
    axes[0].set_title("Activations & Their Derivatives")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    axes[1].semilogy(depths, vanishing_max, "o-", label="Best-case sigmoid (z=0, 0.25^L)", color="tab:blue")
    axes[1].semilogy(depths, vanishing_sat, "s-", label="Saturated sigmoid (z=3)", color="tab:red")
    axes[1].semilogy(depths, np.ones_like(depths, dtype=float), "--", label="Active ReLU (1^L)", color="tab:green")
    axes[1].set_xlabel("Network Depth L")
    axes[1].set_ylabel("Gradient Scale (log)")
    axes[1].set_title("Chain Rule Multiplication: Vanishing Gradients")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_calculus_plot()
    print(f"Saved plot to {p}")
