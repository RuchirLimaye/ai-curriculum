"""Track B: Compare scratch entropy/KL/CE with SciPy/PyTorch and plot asymmetry."""
from pathlib import Path
import numpy as np
from scipy import stats
import torch
import torch.nn.functional as F


def scipy_entropy_and_kl(p: np.ndarray, q: np.ndarray) -> tuple[float, float]:
    return float(stats.entropy(p)), float(stats.entropy(p, q))


def torch_softmax_ce_and_grad(logits: np.ndarray, y_onehot: np.ndarray) -> tuple[float, np.ndarray]:
    t_logits = torch.tensor(logits, dtype=torch.float64, requires_grad=True)
    target_idx = torch.tensor(int(np.argmax(y_onehot)), dtype=torch.long)
    loss = F.cross_entropy(t_logits.unsqueeze(0), target_idx.unsqueeze(0))
    loss.backward()
    return float(loss.item()), t_logits.grad.numpy().copy()


def generate_info_theory_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from .scratch import kl_divergence

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "entropy_and_kl_asymmetry.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    # Panel 1: Binary entropy H(p)
    ps = np.linspace(0.001, 0.999, 200)
    H = -(ps * np.log2(ps) + (1.0 - ps) * np.log2(1.0 - ps))
    axes[0].plot(ps, H, color="tab:blue", lw=2.2)
    axes[0].plot(0.5, 1.0, "o", color="tab:red", label="Max uncertainty (1 bit)")
    axes[0].set_xlabel("p = P(Heads)")
    axes[0].set_ylabel("Entropy H(p) [bits]")
    axes[0].set_title("Binary Entropy Peaks at Maximum Uncertainty")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    # Panel 2: KL asymmetry D_KL(P || Q) vs D_KL(Q || P)
    q_vals = np.linspace(0.05, 0.95, 100)
    p_ref = np.array([0.8, 0.2])
    kl_pq = [kl_divergence(p_ref, np.array([q, 1.0 - q])) for q in q_vals]
    kl_qp = [kl_divergence(np.array([q, 1.0 - q]), p_ref) for q in q_vals]
    axes[1].plot(q_vals, kl_pq, label="D_KL(P || Q)", color="tab:green", lw=2)
    axes[1].plot(q_vals, kl_qp, "--", label="D_KL(Q || P)", color="tab:orange", lw=2)
    axes[1].axvline(0.8, linestyle=":", color="black", label="P = [0.8, 0.2]")
    axes[1].set_xlabel("q = Q(0)")
    axes[1].set_ylabel("KL Divergence [nats]")
    axes[1].set_title("KL Divergence is Asymmetric: D(P||Q) != D(Q||P)")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_info_theory_plot()
    print(f"Saved plot to {p}")
