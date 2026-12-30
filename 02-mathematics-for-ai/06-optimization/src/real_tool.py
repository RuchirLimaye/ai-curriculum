"""Track B: Compare scratch optimizers with PyTorch and plot learning-rate behavior."""
from pathlib import Path
import numpy as np
import torch


def run_torch_sgd(x0: np.ndarray, a: float = 1.0, b: float = 20.0, lr: float = 0.08, steps: int = 50) -> np.ndarray:
    p = torch.tensor(x0, dtype=torch.float64, requires_grad=True)
    opt = torch.optim.SGD([p], lr=lr)
    path = [p.detach().numpy().copy()]
    for _ in range(steps):
        opt.zero_grad()
        loss = 0.5 * (a * p[0] ** 2 + b * p[1] ** 2)
        loss.backward()
        opt.step()
        path.append(p.detach().numpy().copy())
    return np.array(path)


def generate_landscape_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .scratch import canyon_loss_and_grad, run_sgd, run_momentum

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "lr_landscapes.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    grad_fn = lambda xy: canyon_loss_and_grad(xy, a=1.0, b=20.0)[1]
    x0 = np.array([4.0, 1.5])
    xs = np.linspace(-4.5, 4.5, 120)
    ys = np.linspace(-2.5, 2.5, 120)
    X, Y = np.meshgrid(xs, ys)
    Z = 0.5 * (X ** 2 + 20.0 * Y ** 2)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, title, paths in [
        (axes[0], "SGD: Too Small vs Good vs Too Big", [
            ("lr=0.01 (slow)", run_sgd(x0, grad_fn, lr=0.01, steps=35), "tab:blue"),
            ("lr=0.08 (good)", run_sgd(x0, grad_fn, lr=0.08, steps=35), "tab:green"),
            ("lr=0.105 (explode!)", run_sgd(x0, grad_fn, lr=0.105, steps=12), "tab:red"),
        ]),
        (axes[1], "Canyon (kappa=20): SGD vs Momentum", [
            ("SGD lr=0.08", run_sgd(x0, grad_fn, lr=0.08, steps=35), "tab:orange"),
            ("Momentum beta=0.8", run_momentum(x0, grad_fn, lr=0.05, beta=0.8, steps=35), "tab:purple"),
        ]),
    ]:
        ax.contour(X, Y, Z, levels=18, cmap="Greys", alpha=0.6)
        for label, p, color in paths:
            ax.plot(p[:, 0], p[:, 1], "o-", markersize=3, label=label, color=color)
        ax.plot(0, 0, "*", markersize=12, color="gold", markeredgecolor="black")
        ax.set_xlim(-4.5, 4.5)
        ax.set_ylim(-2.5, 2.5)
        ax.set_title(title)
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_landscape_plot()
    print(f"Saved plot to {p}")
