"""Track B: PyTorch nn.Embedding Skip-gram + 2D PCA visualization."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn
from src.scratch import build_vocab

TOY_CORPUS = [
    "king rules the kingdom with a crown",
    "queen rules the kingdom with a crown",
    "man works in the kingdom",
    "woman works in the kingdom",
    "king is a strong man",
    "queen is a wise woman",
    "cat sleeps on the warm mat",
    "dog sleeps on the warm rug",
    "cat and dog are friendly pets",
] * 8


def train_torch_skipgram(corpus: list[str], dim: int = 16, epochs: int = 60) -> tuple[dict[str, np.ndarray], list[float]]:
    torch.manual_seed(42)
    w2i, i2w = build_vocab(corpus)
    v_size = len(i2w)
    pairs = []
    for line in corpus:
        ids = [w2i[w] for w in line.lower().split()]
        for i, c in enumerate(ids):
            for j in range(max(0, i - 2), min(len(ids), i + 3)):
                if i != j:
                    pairs.append((c, ids[j]))
    centers = torch.tensor([p[0] for p in pairs], dtype=torch.long)
    contexts = torch.tensor([p[1] for p in pairs], dtype=torch.long)

    in_emb = nn.Embedding(v_size, dim)
    out_emb = nn.Linear(dim, v_size, bias=False)
    opt = torch.optim.Adam(list(in_emb.parameters()) + list(out_emb.parameters()), lr=0.05)
    loss_fn = nn.CrossEntropyLoss()

    losses = []
    for _ in range(epochs):
        opt.zero_grad()
        logits = out_emb(in_emb(centers))
        loss = loss_fn(logits, contexts)
        loss.backward()
        opt.step()
        losses.append(float(loss.item()))

    vecs = in_emb.weight.detach().numpy()
    return {w: vecs[w2i[w]] for w in i2w}, losses


def generate_word_space_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.decomposition import PCA

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "word_space.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    embs, losses = train_torch_skipgram(TOY_CORPUS)
    words = ["king", "queen", "man", "woman", "cat", "dog", "crown", "kingdom"]
    mat = np.stack([embs[w] for w in words])
    coords = PCA(n_components=2).fit_transform(mat)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].scatter(coords[:, 0], coords[:, 1], color="tab:blue", s=60)
    for idx, w in enumerate(words):
        axes[0].annotate(w, (coords[idx, 0] + 0.04, coords[idx, 1] + 0.04), fontsize=10)
    axes[0].set_title("2D PCA of Learned PyTorch Word Embeddings")
    axes[0].grid(alpha=0.3)

    axes[1].plot(losses, color="tab:orange", linewidth=2)
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Cross-Entropy Loss")
    axes[1].set_title("Skip-gram Training Loss")
    axes[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_word_space_plot()
    print(f"Saved plot to {p}")
