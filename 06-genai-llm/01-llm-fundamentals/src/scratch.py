"""Scratch implementations for Quest 01: BPE, causal attention, perplexity, and top-p."""
from collections import Counter
import numpy as np


def train_bpe_merges(words: list[str], num_merges: int) -> list[tuple[str, str]]:
    """Learn `num_merges` Byte-Pair Encoding merge rules from a list of words."""
    vocab = [list(w) + ["</w>"] for w in words]
    merges: list[tuple[str, str]] = []
    for _ in range(num_merges):
        pairs = Counter()
        for tokens in vocab:
            for a, b in zip(tokens, tokens[1:]):
                pairs[(a, b)] += 1
        if not pairs:
            break
        best = pairs.most_common(1)[0][0]
        merges.append(best)
        merged_tok = best[0] + best[1]
        new_vocab = []
        for tokens in vocab:
            i, out = 0, []
            while i < len(tokens):
                if i + 1 < len(tokens) and (tokens[i], tokens[i + 1]) == best:
                    out.append(merged_tok)
                    i += 2
                else:
                    out.append(tokens[i])
                    i += 1
            new_vocab.append(out)
        vocab = new_vocab
    return merges


def causal_attention(q: np.ndarray, k: np.ndarray, v: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute causal masked scaled dot-product attention for shapes (T, d_k), (T, d_v)."""
    t, d_k = q.shape
    scores = (q @ k.T) / np.sqrt(d_k)
    mask = np.triu(np.full((t, t), -1e9), k=1)
    scores = scores + mask
    scores = scores - np.max(scores, axis=-1, keepdims=True)
    weights = np.exp(scores)
    weights = weights / np.sum(weights, axis=-1, keepdims=True)
    return weights @ v, weights


def perplexity_from_probs(probs: np.ndarray) -> float:
    """Compute perplexity exp(-mean(log(p))) from next-token probabilities."""
    p = np.clip(np.asarray(probs, dtype=float), 1e-12, 1.0)
    return float(np.exp(-np.mean(np.log(p))))


def top_p_filter(logits: np.ndarray, temperature: float = 1.0, top_p: float = 0.9) -> np.ndarray:
    """Apply temperature scaling and nucleus (top-p) filtering, returning valid probabilities."""
    if temperature <= 0:
        raise ValueError("temperature must be positive")
    scaled = np.asarray(logits, dtype=float) / temperature
    scaled = scaled - np.max(scaled)
    probs = np.exp(scaled)
    probs /= np.sum(probs)

    order = np.argsort(probs)[::-1]
    sorted_probs = probs[order]
    cum = np.cumsum(sorted_probs)
    keep_count = int(np.searchsorted(cum, top_p, side="left")) + 1
    keep_count = min(keep_count, len(probs))

    filtered = np.zeros_like(probs)
    kept_idx = order[:keep_count]
    filtered[kept_idx] = probs[kept_idx]
    filtered /= np.sum(filtered)
    return filtered
