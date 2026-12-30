"""Track B: Arcade A5 — Tiny Shakespeare GPT character generator in PyTorch."""
from pathlib import Path
import torch
import torch.nn as nn
import torch.nn.functional as F

TINY_SHAKESPEARE_SAMPLE = (
    "First Citizen:\n"
    "Before we proceed any further, hear me speak.\n\n"
    "All:\n"
    "Speak, speak.\n\n"
    "First Citizen:\n"
    "You are all resolved rather to die than to famish?\n\n"
    "All:\n"
    "Resolved. resolved.\n\n"
    "First Citizen:\n"
    "First, you know Caius Marcius is chief enemy to the people.\n\n"
    "All:\n"
    "We know't, we know't.\n\n"
    "First Citizen:\n"
    "Let us kill him, and we'll have corn at our own price.\n"
    "Is't a verdict?\n\n"
    "All:\n"
    "No more talking on't; let it be done: away, away!\n"
)


class CausalBlock(nn.Module):
    def __init__(self, d_model: int, n_heads: int):
        super().__init__()
        self.ln1 = nn.LayerNorm(d_model)
        self.qkv = nn.Linear(d_model, 3 * d_model)
        self.proj = nn.Linear(d_model, d_model)
        self.n_heads = n_heads
        self.ln2 = nn.LayerNorm(d_model)
        self.ffn = nn.Sequential(
            nn.Linear(d_model, 4 * d_model),
            nn.GELU(),
            nn.Linear(4 * d_model, d_model),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, T, D = x.shape
        h = self.ln1(x)
        q, k, v = self.qkv(h).chunk(3, dim=-1)
        d_k = D // self.n_heads
        q = q.view(B, T, self.n_heads, d_k).transpose(1, 2)
        k = k.view(B, T, self.n_heads, d_k).transpose(1, 2)
        v = v.view(B, T, self.n_heads, d_k).transpose(1, 2)
        attn = F.scaled_dot_product_attention(q, k, v, is_causal=True)
        x = x + self.proj(attn.transpose(1, 2).contiguous().view(B, T, D))
        x = x + self.ffn(self.ln2(x))
        return x


class TinyShakespeareGPT(nn.Module):
    def __init__(self, vocab_size: int, block_size: int = 48, d_model: int = 64, n_heads: int = 4, n_layers: int = 2):
        super().__init__()
        self.block_size = block_size
        self.tok_emb = nn.Embedding(vocab_size, d_model)
        self.pos_emb = nn.Embedding(block_size, d_model)
        self.blocks = nn.ModuleList([CausalBlock(d_model, n_heads) for _ in range(n_layers)])
        self.ln_f = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, vocab_size)

    def forward(self, idx: torch.Tensor, targets: torch.Tensor | None = None):
        B, T = idx.shape
        pos = torch.arange(T, device=idx.device)
        x = self.tok_emb(idx) + self.pos_emb(pos)
        for blk in self.blocks:
            x = blk(x)
        logits = self.head(self.ln_f(x))
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
        return logits, loss

    @torch.no_grad()
    def generate(self, idx: torch.Tensor, max_new_tokens: int = 80, temperature: float = 0.8) -> torch.Tensor:
        for _ in range(max_new_tokens):
            idx_cond = idx[:, -self.block_size :]
            logits, _ = self(idx_cond)
            logits = logits[:, -1, :] / temperature
            probs = F.softmax(logits, dim=-1)
            next_tok = torch.multinomial(probs, num_samples=1)
            idx = torch.cat([idx, next_tok], dim=1)
        return idx


def generate_arcade_a5_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "tiny_shakespeare_a5.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    chars = sorted(set(TINY_SHAKESPEARE_SAMPLE))
    stoi = {c: i for i, c in enumerate(chars)}
    itos = {i: c for c, i in stoi.items()}
    data = torch.tensor([stoi[c] for c in TINY_SHAKESPEARE_SAMPLE], dtype=torch.long)

    torch.manual_seed(42)
    block_size = 48
    model = TinyShakespeareGPT(vocab_size=len(chars), block_size=block_size, d_model=64, n_heads=4, n_layers=2)
    opt = torch.optim.AdamW(model.parameters(), lr=3e-3)

    losses = []
    for _ in range(180):
        ix = torch.randint(0, len(data) - block_size - 1, (16,))
        xb = torch.stack([data[i : i + block_size] for i in ix])
        yb = torch.stack([data[i + 1 : i + 1 + block_size] for i in ix])
        opt.zero_grad()
        _, loss = model(xb, yb)
        loss.backward()
        opt.step()
        losses.append(float(loss.item()))

    model.eval()
    prompt = torch.tensor([[stoi["F"]]], dtype=torch.long)
    gen_ids = model.generate(prompt, max_new_tokens=90, temperature=0.8)[0].tolist()
    sample_text = "".join(itos[i] for i in gen_ids)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].plot(losses, color="tab:green", linewidth=2)
    axes[0].set_xlabel("Training Step")
    axes[0].set_ylabel("Cross-Entropy Loss")
    axes[0].set_title("Arcade A5: Tiny Shakespeare GPT Training")
    axes[0].grid(True, alpha=0.3)

    axes[1].axis("off")
    axes[1].text(0.02, 0.95, "Generated Sample:\n\n" + sample_text, va="top", family="monospace", fontsize=9)
    axes[1].set_title("Autoregressive Character Generation")

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_arcade_a5_plot()
    print(f"Saved plot to {p}")