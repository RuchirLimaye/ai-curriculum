"""Track B: PyTorch optimizer & norm comparison + canyon loss-curve plot."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn


def torch_adam_step(param_np: np.ndarray, grad_np: np.ndarray, lr: float = 1e-2) -> np.ndarray:
    p = torch.tensor(param_np, dtype=torch.float64, requires_grad=True)
    opt = torch.optim.Adam([p], lr=lr, betas=(0.9, 0.999), eps=1e-8)
    p.grad = torch.tensor(grad_np, dtype=torch.float64)
    opt.step()
    return p.detach().numpy()


def torch_layer_norm(x_np: np.ndarray, gamma_np: np.ndarray, beta_np: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    ln = nn.LayerNorm(x_np.shape[-1], eps=eps, dtype=torch.float64)
    with torch.no_grad():
        ln.weight.copy_(torch.tensor(gamma_np, dtype=torch.float64))
        ln.bias.copy_(torch.tensor(beta_np, dtype=torch.float64))
    return ln(torch.tensor(x_np, dtype=torch.float64)).detach().numpy()


def generate_optimizer_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "optimizer_comparison.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Ill-conditioned 2D canyon: L(x, y) = 0.5 * (0.05 * x^2 + 10.0 * y^2)
    def run_opt(opt_fn):
        w = torch.tensor([4.0, 2.0], dtype=torch.float32, requires_grad=True)
        opt = opt_fn([w])
        losses = []
        for _ in range(120):
            opt.zero_grad()
            loss = 0.5 * (0.05 * w[0] ** 2 + 10.0 * w[1] ** 2)
            loss.backward()
            opt.step()
            losses.append(float(loss.item()))
        return losses

    l_sgd = run_opt(lambda params: torch.optim.SGD(params, lr=0.08))
    l_mom = run_opt(lambda params: torch.optim.SGD(params, lr=0.08, momentum=0.9))
    l_adam = run_opt(lambda params: torch.optim.Adam(params, lr=0.15))

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(l_sgd, label="SGD (lr=0.08)", linewidth=2)
    ax.plot(l_mom, label="SGD + Momentum (0.9)", linewidth=2)
    ax.plot(l_adam, label="Adam (lr=0.15)", linewidth=2)
    ax.set_yscale("log")
    ax.set_xlabel("Optimization Step")
    ax.set_ylabel("Canyon Loss (log scale)")
    ax.set_title("Ill-Conditioned Canyon: SGD vs Momentum vs Adam")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_optimizer_plot()
    print(f"Saved plot to {p}")