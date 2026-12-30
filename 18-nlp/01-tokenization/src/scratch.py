"""Track A: Byte Pair Encoding (BPE) from scratch in pure Python."""
from collections import Counter, defaultdict


def build_char_vocab(texts: list[str]) -> dict[tuple[str, ...], int]:
    """Split whitespace-delimited words into character tuples with </w> marker."""
    counts: Counter[tuple[str, ...]] = Counter()
    for line in texts:
        for word in line.strip().split():
            if word:
                counts[tuple(list(word) + ["</w>"])] += 1
    return dict(counts)


def get_pair_counts(vocab: dict[tuple[str, ...], int]) -> Counter[tuple[str, str]]:
    """Count adjacent symbol pairs weighted by word frequency."""
    pairs: Counter[tuple[str, str]] = Counter()
    for symbols, freq in vocab.items():
        for i in range(len(symbols) - 1):
            pairs[(symbols[i], symbols[i + 1])] += freq
    return pairs


def merge_pair(pair: tuple[str, str], vocab: dict[tuple[str, ...], int]) -> dict[tuple[str, ...], int]:
    """Merge every occurrence of `pair` in `vocab`."""
    merged: dict[tuple[str, ...], int] = {}
    a, b = pair
    ab = a + b
    for symbols, freq in vocab.items():
        out: list[str] = []
        i = 0
        while i < len(symbols):
            if i < len(symbols) - 1 and symbols[i] == a and symbols[i + 1] == b:
                out.append(ab)
                i += 2
            else:
                out.append(symbols[i])
                i += 1
        merged[tuple(out)] = freq
    return merged


def train_bpe(texts: list[str], num_merges: int) -> list[tuple[str, str]]:
    """Learn up to `num_merges` BPE merge rules from `texts`."""
    vocab = build_char_vocab(texts)
    merges: list[tuple[str, str]] = []
    for _ in range(num_merges):
        pairs = get_pair_counts(vocab)
        if not pairs:
            break
        best_pair = max(pairs.items(), key=lambda kv: (kv[1], kv[0]))[0]
        if pairs[best_pair] < 2:
            break
        vocab = merge_pair(best_pair, vocab)
        merges.append(best_pair)
    return merges


def encode_word(word: str, merges: list[tuple[str, str]]) -> list[str]:
    """Encode a single word using learned BPE merges in priority order."""
    if not word:
        return []
    symbols = list(word) + ["</w>"]
    rank = {pair: idx for idx, pair in enumerate(merges)}
    while len(symbols) > 1:
        candidates = [(rank[p], i, p) for i in range(len(symbols) - 1) if (p := (symbols[i], symbols[i + 1])) in rank]
        if not candidates:
            break
        _, _, best = min(candidates)
        a, b = best
        new_symbols: list[str] = []
        i = 0
        while i < len(symbols):
            if i < len(symbols) - 1 and symbols[i] == a and symbols[i + 1] == b:
                new_symbols.append(a + b)
                i += 2
            else:
                new_symbols.append(symbols[i])
                i += 1
        symbols = new_symbols
    return symbols


def encode_text(text: str, merges: list[tuple[str, str]]) -> list[str]:
    """Encode full text into a flat list of BPE subword tokens."""
    tokens: list[str] = []
    for word in text.strip().split():
        tokens.extend(encode_word(word, merges))
    return tokens


def decode_tokens(tokens: list[str]) -> str:
    """Reconstruct whitespace-separated text from BPE tokens."""
    joined = "".join(tokens)
    return joined.replace("</w>", " ").strip()
