"""Scratch implementations for Quest 06: ROUGE-1, ROUGE-L, BLEU-1, Cohen's kappa, debiased judge."""
from collections import Counter
import math


def _tokenize(text: str) -> list[str]:
    return text.lower().strip().split()


def rouge_1_f1(pred: str, ref: str) -> float:
    """Compute unigram ROUGE-1 F1 between prediction and reference."""
    p_toks, r_toks = _tokenize(pred), _tokenize(ref)
    if not p_toks or not r_toks:
        return 0.0
    overlap = sum((Counter(p_toks) & Counter(r_toks)).values())
    if overlap == 0:
        return 0.0
    prec = overlap / len(p_toks)
    rec = overlap / len(r_toks)
    return 2 * prec * rec / (prec + rec)


def rouge_l_f1(pred: str, ref: str) -> float:
    """Compute Longest Common Subsequence (ROUGE-L) F1."""
    p_toks, r_toks = _tokenize(pred), _tokenize(ref)
    m, n = len(p_toks), len(r_toks)
    if m == 0 or n == 0:
        return 0.0
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if p_toks[i - 1] == r_toks[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    lcs = dp[m][n]
    if lcs == 0:
        return 0.0
    prec = lcs / m
    rec = lcs / n
    return 2 * prec * rec / (prec + rec)


def bleu_1(pred: str, ref: str) -> float:
    """Compute clipped unigram BLEU-1 with brevity penalty."""
    p_toks, r_toks = _tokenize(pred), _tokenize(ref)
    if not p_toks or not r_toks:
        return 0.0
    p_counts, r_counts = Counter(p_toks), Counter(r_toks)
    clipped = sum(min(cnt, r_counts[tok]) for tok, cnt in p_counts.items())
    precision = clipped / len(p_toks)
    c, r = len(p_toks), len(r_toks)
    bp = 1.0 if c > r else math.exp(1.0 - r / c)
    return bp * precision


def cohens_kappa(rater_a: list, rater_b: list) -> float:
    """Compute Cohen's kappa inter-rater agreement."""
    if len(rater_a) != len(rater_b) or not rater_a:
        raise ValueError("rater lists must be non-empty and equal length")
    n = len(rater_a)
    po = sum(a == b for a, b in zip(rater_a, rater_b)) / n
    labels = set(rater_a) | set(rater_b)
    pe = sum((rater_a.count(lbl) / n) * (rater_b.count(lbl) / n) for lbl in labels)
    if pe == 1.0:
        return 1.0
    return (po - pe) / (1.0 - pe)


def debiased_pairwise_judge(ab_winner: str, ba_winner: str) -> str:
    """
    Resolve position bias across (A, B) and (B, A) judge calls.
    `ab_winner` is 'first', 'second', or 'tie' when A is shown first.
    `ba_winner` is 'first', 'second', or 'tie' when B is shown first.
    Returns 'A', 'B', or 'tie'.
    """
    if ab_winner == "first" and ba_winner == "second":
        return "A"
    if ab_winner == "second" and ba_winner == "first":
        return "B"
    return "tie"
