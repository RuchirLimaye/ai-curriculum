"""Track B: Compare BLEU & ROUGE-1 across candidate translations + plot."""
from pathlib import Path
from src.scratch import bleu_score, rouge1_f1

REFERENCE = "the cat is sitting on the mat"
CANDIDATES = {
    "Exact Match": "the cat is sitting on the mat",
    "Good Paraphrase": "a cat is on the mat",
    "Repetition Attack": "the the the the the the the",
    "Truncated": "the cat",
}


def evaluate_candidates() -> dict[str, tuple[float, float]]:
    results: dict[str, tuple[float, float]] = {}
    for name, cand in CANDIDATES.items():
        b = bleu_score(cand, REFERENCE, max_n=2)
        _, _, r1 = rouge1_f1(cand, REFERENCE)
        results[name] = (b, r1)
    return results


def generate_eval_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "eval_metrics.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    res = evaluate_candidates()
    names = list(res.keys())
    bleus = [res[k][0] for k in names]
    rouges = [res[k][1] for k in names]
    x = np.arange(len(names))
    w = 0.35

    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.bar(x - w / 2, bleus, width=w, label="BLEU-2", color="tab:blue")
    ax.bar(x + w / 2, rouges, width=w, label="ROUGE-1 F1", color="tab:orange")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=15)
    ax.set_ylim(0, 1.1)
    ax.set_ylabel("Score")
    ax.set_title("Grading Machine Writing: BLEU-2 vs. ROUGE-1 F1")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_eval_plot()
    print(f"Saved plot to {p}")
