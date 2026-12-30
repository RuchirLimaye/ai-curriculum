"""Track B: PyTorch Seq2Seq with Attention on toy EN->FR pairs + attention heatmap."""
from pathlib import Path
import numpy as np
import torch
import torch.nn as nn

PAIRS = [
    (["i", "love", "nlp"], ["j", "aime", "nlp"]),
    (["i", "love", "ai"], ["j", "aime", "ia"]),
    (["cats", "sleep", "now"], ["chats", "dorment", "maintenant"]),
    (["dogs", "run", "fast"], ["chiens", "courent", "vite"]),
    (["we", "learn", "math"], ["nous", "apprenons", "maths"]),
] * 8


class AttnSeq2Seq(nn.Module):
    def __init__(self, src_v: int, tgt_v: int, dim: int = 24):
        super().__init__()
        self.src_emb = nn.Embedding(src_v, dim)
        self.tgt_emb = nn.Embedding(tgt_v, dim)
        self.enc = nn.GRU(dim, dim, batch_first=True)
        self.dec = nn.GRU(dim * 2, dim, batch_first=True)
        self.proj = nn.Linear(dim * 2, tgt_v)

    def forward(self, src_ids: torch.Tensor, tgt_in_ids: torch.Tensor):
        enc_out, h = self.enc(self.src_emb(src_ids))
        T_tgt = tgt_in_ids.shape[1]
        logits_list = []
        attn_weights = []
        for t in range(T_tgt):
            y_t = self.tgt_emb(tgt_in_ids[:, t : t + 1])
            scores = torch.bmm(h.transpose(0, 1), enc_out.transpose(1, 2))
            alpha = torch.softmax(scores, dim=-1)
            ctx = torch.bmm(alpha, enc_out)
            dec_in = torch.cat([y_t, ctx], dim=-1)
            out, h = self.dec(dec_in, h)
            logits_list.append(self.proj(torch.cat([out, ctx], dim=-1)))
            attn_weights.append(alpha.squeeze(1))
        return torch.cat(logits_list, dim=1), torch.stack(attn_weights, dim=1)


def train_toy_mt(epochs: int = 60):
    torch.manual_seed(42)
    src_words = sorted({w for s, _ in PAIRS for w in s})
    tgt_words = ["<BOS>", "<EOS>"] + sorted({w for _, t in PAIRS for w in t})
    s2i = {w: i for i, w in enumerate(src_words)}
    t2i = {w: i for i, w in enumerate(tgt_words)}

    model = AttnSeq2Seq(len(src_words), len(tgt_words))
    opt = torch.optim.Adam(model.parameters(), lr=0.02)
    loss_fn = nn.CrossEntropyLoss()

    losses = []
    for _ in range(epochs):
        ep_loss = 0.0
        for s, t in PAIRS[:5]:
            src = torch.tensor([[s2i[w] for w in s]], dtype=torch.long)
            tgt_in = torch.tensor([[t2i["<BOS>"]] + [t2i[w] for w in t]], dtype=torch.long)
            tgt_out = torch.tensor([[t2i[w] for w in t] + [t2i["<EOS>"]]], dtype=torch.long)
            opt.zero_grad()
            logits, _ = model(src, tgt_in)
            loss = loss_fn(logits.view(-1, len(tgt_words)), tgt_out.view(-1))
            loss.backward()
            opt.step()
            ep_loss += float(loss.item())
        losses.append(ep_loss / 5.0)
    return model, s2i, t2i, losses


def generate_mt_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "mt_attention.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    model, s2i, t2i, losses = train_toy_mt()
    s, t = PAIRS[0]
    src = torch.tensor([[s2i[w] for w in s]], dtype=torch.long)
    tgt_in = torch.tensor([[t2i["<BOS>"]] + [t2i[w] for w in t]], dtype=torch.long)
    with torch.no_grad():
        _, attn = model(src, tgt_in)
    attn_np = attn.squeeze(0).numpy()[: len(t), :]

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
    im = axes[0].imshow(attn_np, cmap="Blues", aspect="auto")
    axes[0].set_xticks(range(len(s)))
    axes[0].set_xticklabels(s)
    axes[0].set_yticks(range(len(t)))
    axes[0].set_yticklabels(t)
    axes[0].set_title("Learned Source-Target Attention")
    fig.colorbar(im, ax=axes[0])

    axes[1].plot(losses, color="tab:purple", linewidth=2)
    axes[1].set_title("Seq2Seq Training Loss")
    axes[1].set_xlabel("Epoch")
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_mt_plot()
    print(f"Saved plot to {p}")
