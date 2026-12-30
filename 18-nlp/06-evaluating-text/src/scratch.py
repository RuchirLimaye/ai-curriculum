"""Track A: Clipped BLEU, ROUGE-1, and Perplexity from scratch."""
from collections import Counter
import math
import numpy as np


def _ngrams(tokens: list[str], n: int) -> Counter[tuple[str, ...]]:
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def clipped_ngram_precision(candidate: list[str], reference: list[str], n: int, smooth: float = 0.0) -> float:
    """Compute clipped n-gram precision."""
    cand_ng = _ngrams(candidate, n)
    ref_ng = _ngrams(reference, n)
    total = sum(cand_ng.values())
    if total == 0:
        return 0.0
    clipped = sum(min(cnt, ref_ng[ng]) for ng, cnt in cand_ng.items())
    return (clipped + smooth) / (total + smooth)


def bleu_score(candidate: str, reference: str, max_n: int = 2, smooth: float = 1e-9) -> float:
    """Compute sentence BLEU with clipped precision and brevity penalty."""
    cand_toks = candidate.lower().split()
    ref_toks = reference.lower().split()
    if not cand_toks or not ref_toks:
        return 0.0
    c, r = len(cand_toks), len(ref_toks)
    bp = 1.0 if c > r else math.exp(1.0 - r / c)
    log_sum = 0.0
    for n in range(1, max_n + 1):
        p_n = clipped_ngram_precision(cand_toks, ref_toks, n, smooth=smooth)
        if p_n <= 0.0:
            return 0.0
        log_sum += math.log(p_n) / max_n
    return bp * math.exp(log_sum)


def rouge1_f1(candidate: str, reference: str) -> tuple[float, float, float]:
    """Return (precision, recall, f1) for ROUGE-1 unigram overlap."""
    cand_toks = candidate.lower().split()
    ref_toks = reference.lower().split()
    if not cand_toks or not ref_toks:
        return 0.0, 0.0, 0.0
    c_cnt = Counter(cand_toks)
    r_cnt = Counter(ref_toks)
    overlap = sum(min(c_cnt[w], r_cnt[w]) for w in c_cnt)
    prec = overlap / len(cand_toks)
    rec = overlap / len(ref_toks)
    f1 = 0.0 if (prec + rec) == 0.0 else 2.0 * prec * rec / (prec + rec)
    return prec, rec, f1


def perplexity(probs: list[float] | np.ndarray) -> float:
    """Compute perplexity exp(-mean(log p_t)) from per-token probabilities."""
    arr = np.asarray(probs, dtype=float)
    if np.any(arr <= 0.0):
        return float("inf")
    return float(np.exp(-np.mean(np.log(arr))))
