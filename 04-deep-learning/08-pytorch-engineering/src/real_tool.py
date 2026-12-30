"""Track B: PyTorch gradient accumulation & clipping verification + grad-norm plot."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn


def compare_full_vs_accumulated_pytorch(X_np: np.ndarray, y_np: np.ndarray, micro_batches: int = 4):
    torch.manual_seed(0)
    m_full = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 1)).double()
    m_acc = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 1)).double()
    m_acc.load_state_dict(m_full.state_dict())

    X_t = torch.tensor(X_np, dtype=torch.float64)
    y_t = torch.tensor(y_np, dtype=torch.float64)
    loss_fn = nn.MSELoss()

    # Full batch
    loss_fn(m_full(X_t), y_t).backward()
    full_grads = [p.grad.detach().numpy().copy() for p in m_full.parameters()]

    # Micro-batch accumulation
    chunk = len(X_t) // micro_batches
    for i in range(micro_batches):
        xb = X_t[i * chunk : (i + 1) * chunk]
        yb = y_t[i * chunk : (i + 1) * chunk]
        (loss_fn(m_acc(xb), yb) / micro_batches).backward()
    acc_grads = [p.grad.detach().numpy().copy() for p in m_acc.parameters()]
    return full_grads, acc_grads


def generate_engineering_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "pytorch_engineering.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    torch.manual_seed(42)
    X = torch.randn(32, 8)
    y = torch.randn(32, 1)

    def run_training(clip: float | None):
        torch.manual_seed(42)
        net = nn.Sequential(nn.Linear(8, 32), nn.ReLU(), nn.Linear(32, 32), nn.ReLU(), nn.Linear(32, 1))
        opt = torch.optim.SGD(net.parameters(), lr=0.25)
        norms = []
        for _ in range(50):
            opt.zero_grad()
            loss = nn.MSELoss()(net(X), y)
            loss.backward()
            if clip is not None:
                norm = float(nn.utils.clip_grad_norm_(net.parameters(), clip).item())
                norms.append(min(norm, clip))
            else:
                norm = float(sum(p.grad.norm().item() ** 2 for p in net.parameters()) ** 0.5)
                norms.append(norm)
            opt.step()
        return norms

    unclipped = run_training(None)
    clipped = run_training(1.0)

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(unclipped, label="Unclipped Grad Norm", linewidth=2)
    ax.plot(clipped, label="Clipped Grad Norm (max_norm=1.0)", linewidth=2)
    ax.set_xlabel("Training Step")
    ax.set_ylabel("Global L2 Gradient Norm")
    ax.set_title("PyTorch Engineering: Effect of Global Gradient Clipping")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_engineering_plot()
    print(f"Saved plot to {p}")