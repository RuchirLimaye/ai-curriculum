"""Track B: PyTorch BiLSTM BIO sequence tagger + training curve."""
from pathlib import Path
import torch
import torch.nn as nn

NER_DATA = [
    (["Ada", "Lovelace", "worked", "in", "London"], ["B-PER", "I-PER", "O", "O", "B-LOC"]),
    (["Alan", "Turing", "studied", "in", "Cambridge"], ["B-PER", "I-PER", "O", "O", "B-LOC"]),
    (["Grace", "Hopper", "built", "compilers", "at", "Navy"], ["B-PER", "I-PER", "O", "O", "O", "B-ORG"]),
    (["Google", "opened", "offices", "in", "Paris"], ["B-ORG", "O", "O", "O", "B-LOC"]),
    (["DeepMind", "is", "based", "in", "London"], ["B-ORG", "O", "O", "O", "B-LOC"]),
    (["Alice", "visited", "New", "York"], ["B-PER", "O", "B-LOC", "I-LOC"]),
] * 6


class BiLSTMTagger(nn.Module):
    def __init__(self, vocab_size: int, tag_size: int, emb_dim: int = 16, hidden_dim: int = 16):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, emb_dim)
        self.lstm = nn.LSTM(emb_dim, hidden_dim, batch_first=True, bidirectional=True)
        self.fc = nn.Linear(hidden_dim * 2, tag_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.fc(self.lstm(self.emb(x))[0])


def train_bilstm_tagger(epochs: int = 45):
    torch.manual_seed(42)
    words = sorted({w for s, _ in NER_DATA for w in s})
    tags = sorted({t for _, ts in NER_DATA for t in ts})
    w2i = {w: i for i, w in enumerate(words)}
    t2i = {t: i for i, t in enumerate(tags)}

    model = BiLSTMTagger(len(words), len(tags))
    opt = torch.optim.Adam(model.parameters(), lr=0.03)
    loss_fn = nn.CrossEntropyLoss()

    losses, accs = [], []
    for _ in range(epochs):
        total_loss, correct, total = 0.0, 0, 0
        for sent, tseq in NER_DATA:
            x = torch.tensor([[w2i[w] for w in sent]], dtype=torch.long)
            y = torch.tensor([[t2i[t] for t in tseq]], dtype=torch.long)
            opt.zero_grad()
            logits = model(x)
            loss = loss_fn(logits.view(-1, len(tags)), y.view(-1))
            loss.backward()
            opt.step()
            total_loss += float(loss.item())
            preds = logits.argmax(dim=-1)
            correct += int((preds == y).sum().item())
            total += y.numel()
        losses.append(total_loss / len(NER_DATA))
        accs.append(correct / total)
    return model, losses, accs


def generate_ner_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "ner_training.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    _, losses, accs = train_bilstm_tagger()
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
    axes[0].plot(losses, color="tab:red", linewidth=2)
    axes[0].set_title("BiLSTM NER Cross-Entropy Loss")
    axes[0].set_xlabel("Epoch")
    axes[0].grid(alpha=0.3)

    axes[1].plot(accs, color="tab:green", linewidth=2)
    axes[1].set_title("Token Tagging Accuracy")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylim(0, 1.05)
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_ner_plot()
    print(f"Saved plot to {p}")
