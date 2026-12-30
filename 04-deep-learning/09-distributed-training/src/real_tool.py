"""Track B: PyTorch multi-rank DDP gradient equivalence + ZeRO memory plot."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn


def simulate_ddp_pytorch(X_np: np.ndarray, y_np: np.ndarray, num_ranks: int = 4):
    """Compare 1 full-batch PyTorch backward pass vs N DDP rank replicas + all-reduce mean."""
    torch.manual_seed(0)
    ref = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 1)).double()
    X_t = torch.tensor(X_np, dtype=torch.float64)
    y_t = torch.tensor(y_np, dtype=torch.float64)
    loss_fn = nn.MSELoss()

    loss_fn(ref(X_t), y_t).backward()
    ref_grads = [p.grad.detach().numpy().copy() for p in ref.parameters()]

    shard = len(X_t) // num_ranks
    rank_grads = []
    for r in range(num_ranks):
        rep = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 1)).double()
        rep.load_state_dict(ref.state_dict())
        xr = X_t[r * shard : (r + 1) * shard]
        yr = y_t[r * shard : (r + 1) * shard]
        loss_fn(rep(xr), yr).backward()
        rank_grads.append([p.grad.detach().numpy().copy() for p in rep.parameters()])

    avg_grads = [
        np.mean([rank_grads[r][i] for r in range(num_ranks)], axis=0)
        for i in range(len(ref_grads))
    ]
    return ref_grads, avg_grads


def generate_zero_memory_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.scratch import zero_memory_gb

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "zero_memory.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    stages = [0, 1, 2, 3]
    labels = ["DDP (Stage 0)", "ZeRO-1", "ZeRO-2", "ZeRO-3 (FSDP)"]
    stats = [zero_memory_gb(7.0, 8, s) for s in stages]

    w = np.array([s["weights_gb"] for s in stats])
    g = np.array([s["grads_gb"] for s in stats])
    o = np.array([s["optimizer_gb"] for s in stats])

    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    x = np.arange(len(labels))
    ax.bar(x, w, label="Weights (BF16)")
    ax.bar(x, g, bottom=w, label="Gradients (BF16)")
    ax.bar(x, o, bottom=w + g, label="Optimizer States (FP32)")
    ax.axhline(80.0, color="red", linestyle="--", linewidth=1.5, label="80 GB A100 Limit")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Static Memory per GPU (GB)")
    ax.set_title("7B Model on 8 GPUs: Static Memory Breakdown (DDP vs ZeRO)")
    ax.legend()
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_zero_memory_plot()
    print(f"Saved plot to {p}")