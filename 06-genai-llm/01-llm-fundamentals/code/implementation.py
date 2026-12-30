import math
from collections import Counter

def learn_bpe_merges(words: list[str], num_merges: int) -> list[tuple[str, str]]:
    vocab = [list(w) + ["</w>"] for w in words]
    merges = []
    for _ in range(num_merges):
        pairs = Counter()
        for w in vocab:
            for i in range(len(w) - 1):
                pairs[(w[i], w[i + 1])] += 1
        if not pairs:
            break
        best = max(pairs, key=pairs.get)
        merges.append(best)
        merged = best[0] + best[1]
        new_vocab = []
        for w in vocab:
            nw, i = [], 0
            while i < len(w):
                if i < len(w) - 1 and (w[i], w[i + 1]) == best:
                    nw.append(merged); i += 2
                else:
                    nw.append(w[i]); i += 1
            new_vocab.append(nw)
        vocab = new_vocab
    return merges

def top_p_filter(probs: list[float], p: float = 0.9) -> list[float]:
    if not (0.0 < p <= 1.0):
        raise ValueError("p must be in (0, 1]")
    indexed = sorted(enumerate(probs), key=lambda x: x[1], reverse=True)
    cum, kept = 0.0, {}
    for idx, val in indexed:
        kept[idx] = val
        cum += val
        if cum >= p:
            break
    s = sum(kept.values())
    return [kept.get(i, 0.0) / s for i in range(len(probs))]
