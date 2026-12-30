"""Track B: PyTorch scaled_dot_product_attention verification + attention heatmap plot."""
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F


def torch_sdpa(
    Q_np: np.ndarray,
    K_np: np.ndarray,
    V_np: np.ndarray,
    is_causal: bool = False,
) -> np.ndarray:
    Q_t = torch.tensor(Q_np, dtype=torch.float64)
    K_t = torch.tensor(K_np, dtype=torch.float64)
    V_t = torch.tensor(V_np, dtype=torch.float64)
    out = F.scaled_dot_product_attention(Q_t, K_t, V_t, is_causal=is_causal)
    return out.numpy()


def generate_attention_heatmap(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.scratch import scaled_dot_product_attention

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "attention_heatmap.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    tokens = ["The", "cat", "sat", "on", "the", "mat"]
    rng = np.random.default_rng(42)
    Q = rng.normal(size=(len(tokens), 8))
    K = rng.normal(size=(len(tokens), 8))
    V = rng.normal(size=(len(tokens), 8))
    # Encourage "sat" -> "cat" and "mat" -> "on"
    K[1] = Q[2] * 1.4
    K[3] = Q[5] * 1.4

    _, w_bidir = scaled_dot_product_attention(Q, K, V, is_causal=False)
    _, w_causal = scaled_dot_product_attention(Q, K, V, is_causal=True)

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3))
    for ax, weights, title in [
        (axes[0], w_bidir, "Bidirectional Attention"),
        (axes[1], w_causal, "Causal (Decoder) Attention"),
    ]:
        im = ax.imshow(weights, cmap="viridis", vmin=0.0, vmax=1.0)
        ax.set_xticks(range(len(tokens)))
        ax.set_yticks(range(len(tokens)))
        ax.set_xticklabels(tokens)
        ax.set_yticklabels(tokens)
        ax.set_xlabel("Key Token")
        ax.set_ylabel("Query Token")
        ax.set_title(title)
    fig.colorbar(im, ax=axes.ravel().tolist(), shrink=0.85, label="Attention Weight")
    fig.suptitle("Scaled Dot-Product Attention Weights", fontsize=12)
    fig.savefig(out_path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_attention_heatmap()
    print(f"Saved plot to {p}")