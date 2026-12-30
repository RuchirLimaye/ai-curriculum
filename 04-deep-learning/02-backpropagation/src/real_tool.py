"""Track B: PyTorch autograd comparison + gradient-flow visualization across activations."""
from pathlib import Path
import torch
import torch.nn as nn


def torch_neuron_loss(x1: float, x2: float, w1: float, w2: float, b: float, target: float):
    """Evaluate the identical 2-input tanh neuron using PyTorch autograd."""
    tx1 = torch.tensor(x1, dtype=torch.float64, requires_grad=True)
    tx2 = torch.tensor(x2, dtype=torch.float64, requires_grad=True)
    tw1 = torch.tensor(w1, dtype=torch.float64, requires_grad=True)
    tw2 = torch.tensor(w2, dtype=torch.float64, requires_grad=True)
    tb = torch.tensor(b, dtype=torch.float64, requires_grad=True)

    pred = torch.tanh(tx1 * tw1 + tx2 * tw2 + tb)
    loss = (pred - target) ** 2
    loss.backward()
    return float(loss.item()), {
        "x1": float(tx1.grad.item()),
        "x2": float(tx2.grad.item()),
        "w1": float(tw1.grad.item()),
        "w2": float(tw2.grad.item()),
        "b": float(tb.grad.item()),
    }


def generate_backprop_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "backprop_grads.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    activations = {
        "Sigmoid": nn.Sigmoid,
        "Tanh": nn.Tanh,
        "ReLU": nn.ReLU,
    }
    depth = 10
    width = 32
    results: dict[str, list[float]] = {}

    for name, act_cls in activations.items():
        torch.manual_seed(42)
        layers = []
        for _ in range(depth):
            lin = nn.Linear(width, width)
            if name == "ReLU":
                nn.init.kaiming_normal_(lin.weight, nonlinearity="relu")
            else:
                nn.init.xavier_normal_(lin.weight)
            layers.extend([lin, act_cls()])
        net = nn.Sequential(*layers)
        x = torch.randn(16, width)
        out = net(x).sum()
        out.backward()
        grad_norms = [float(m.weight.grad.norm().item()) for m in net if isinstance(m, nn.Linear)]
        results[name] = grad_norms

    fig, ax = plt.subplots(figsize=(7.5, 4.3))
    layers_idx = list(range(1, depth + 1))
    for name, norms in results.items():
        ax.plot(layers_idx, norms, marker="o", label=name)
    ax.set_yscale("log")
    ax.set_xlabel("Layer Index (1 = earliest, 10 = closest to loss)")
    ax.set_ylabel("Gradient L2 Norm (log scale)")
    ax.set_title("Backpropagation Gradient Flow: Sigmoid vs Tanh vs ReLU (10 Layers)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_backprop_plot()
    print(f"Saved plot to {p}")
