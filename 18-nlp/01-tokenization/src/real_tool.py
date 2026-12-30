"""Track B: Compare word, char, and BPE tokenization compression curves."""
from pathlib import Path
from src.scratch import train_bpe, encode_text

CORPUS = [
    "natural language processing turns raw text into tokens and vectors",
    "subword tokenization balances vocabulary size and sequence length",
    "byte pair encoding merges frequent character pairs into subwords",
    "transformers process subword tokens using self attention layers",
    "rare words split into known prefixes stems and suffixes without unknown tokens",
    "language models predict the next subword token given previous context",
]


def measure_compression(texts: list[str], merge_steps: list[int]) -> tuple[list[int], list[float]]:
    """Return (vocab_sizes, avg_tokens_per_word) for each merge count."""
    words = [w for line in texts for w in line.split()]
    base_chars = set("".join(words)) | {"</w>"}
    vocab_sizes: list[int] = []
    fertilities: list[float] = []
    for k in merge_steps:
        merges = train_bpe(texts, k)
        tokens = encode_text(" ".join(words), merges)
        vocab_sizes.append(len(base_chars) + len(merges))
        fertilities.append(len(tokens) / len(words))
    return vocab_sizes, fertilities


def generate_bpe_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "bpe_compression.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    steps = [0, 10, 20, 40, 60, 80, 100]
    vocab_sizes, fertilities = measure_compression(CORPUS, steps)

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.plot(vocab_sizes, fertilities, marker="o", color="tab:blue", linewidth=2)
    ax.axhline(1.0, linestyle="--", color="tab:green", label="Word-level fertility (1.0)")
    ax.set_xlabel("Vocabulary Size (|V|)")
    ax.set_ylabel("Fertility (Tokens per Word)")
    ax.set_title("BPE Tradeoff: Vocabulary Size vs. Sequence Length")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_bpe_plot()
    print(f"Saved plot to {p}")
