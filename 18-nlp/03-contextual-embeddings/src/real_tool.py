"""Track B: PyTorch MultiheadAttention contextual encoder + Arcade A9 notes similarity heatmap."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn

NOTES_DB = [
    "river bank water fish stream",
    "bank account money deposit loan",
    "neural network gradient descent backprop",
    "transformer attention query key value",
    "python list dictionary comprehension code",
    "docker container kubernetes deploy pod",
]

QUERIES = [
    "fishing near the bank",
    "deposit cash at bank",
    "train deep learning model",
]


def build_vocab_and_encoder(notes: list[str], queries: list[str], dim: int = 16):
    torch.manual_seed(7)
    words = sorted({w for s in notes + queries for w in s.lower().split()})
    w2i = {w: i for i, w in enumerate(words)}
    emb = nn.Embedding(len(words), dim)
    mha = nn.MultiheadAttention(embed_dim=dim, num_heads=2, batch_first=True)
    return w2i, emb, mha


def encode_torch_text(text: str, w2i: dict[str, int], emb: nn.Embedding, mha: nn.MultiheadAttention) -> np.ndarray:
    ids = torch.tensor([[w2i[w] for w in text.lower().split() if w in w2i]], dtype=torch.long)
    with torch.no_grad():
        x = emb(ids)
        out, _ = mha(x, x, x)
        pooled = out.mean(dim=1).squeeze(0)
        pooled = pooled / (pooled.norm() + 1e-12)
    return pooled.numpy()


def generate_similarity_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "contextual_similarity.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    w2i, emb, mha = build_vocab_and_encoder(NOTES_DB, QUERIES)
    q_vecs = np.stack([encode_torch_text(q, w2i, emb, mha) for q in QUERIES])
    n_vecs = np.stack([encode_torch_text(n, w2i, emb, mha) for n in NOTES_DB])
    sim_matrix = q_vecs @ n_vecs.T

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    im = ax.imshow(sim_matrix, cmap="YlGnBu", aspect="auto")
    ax.set_xticks(range(len(NOTES_DB)))
    ax.set_xticklabels([f"Note {i}" for i in range(len(NOTES_DB))], rotation=20)
    ax.set_yticks(range(len(QUERIES)))
    ax.set_yticklabels(QUERIES)
    ax.set_title("Arcade A9: Query-to-Note Cosine Similarity (Contextual Embeddings)")
    fig.colorbar(im, ax=ax)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_similarity_plot()
    print(f"Saved plot to {p}")
