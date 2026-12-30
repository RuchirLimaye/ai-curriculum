"""Track A: Co-occurrence PPMI+SVD and Skip-gram with Negative Sampling in NumPy."""
import numpy as np


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na == 0.0 or nb == 0.0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def build_vocab(corpus: list[str]) -> tuple[dict[str, int], list[str]]:
    words = sorted({w for line in corpus for w in line.lower().split()})
    return {w: i for i, w in enumerate(words)}, words


def build_cooccurrence_embeddings(corpus: list[str], window: int = 2, dim: int = 8) -> tuple[dict[str, np.ndarray], np.ndarray]:
    """Build dense word vectors via PPMI + truncated SVD."""
    w2i, i2w = build_vocab(corpus)
    n = len(i2w)
    cooc = np.zeros((n, n), dtype=float)
    for line in corpus:
        toks = line.lower().split()
        for i, w in enumerate(toks):
            wi = w2i[w]
            for j in range(max(0, i - window), min(len(toks), i + window + 1)):
                if i != j:
                    cooc[wi, w2i[toks[j]]] += 1.0
    total = cooc.sum()
    if total == 0:
        return {w: np.zeros(dim) for w in i2w}, np.zeros((n, dim))
    p_ij = cooc / total
    p_i = cooc.sum(axis=1, keepdims=True) / total
    p_j = cooc.sum(axis=0, keepdims=True) / total
    with np.errstate(divide="ignore", invalid="ignore"):
        pmi = np.log2(np.where(p_ij > 0, p_ij / (p_i @ p_j + 1e-12), 1.0))
    ppmi = np.maximum(pmi, 0.0)
    u, s, _ = np.linalg.svd(ppmi, full_matrices=False)
    k = min(dim, u.shape[1])
    vecs = u[:, :k] * np.sqrt(s[:k])
    return {w: vecs[w2i[w]] for w in i2w}, vecs


def _sigmoid(x: np.ndarray) -> np.ndarray:
    x = np.clip(x, -20.0, 20.0)
    return 1.0 / (1.0 + np.exp(-x))


def train_skipgram_ns(
    corpus: list[str], dim: int = 16, window: int = 2, neg_k: int = 4, lr: float = 0.05, epochs: int = 80, seed: int = 42
) -> dict[str, np.ndarray]:
    """Train Skip-gram with Negative Sampling from scratch in NumPy."""
    rng = np.random.default_rng(seed)
    w2i, i2w = build_vocab(corpus)
    v_size = len(i2w)
    W_in = rng.normal(0.0, 0.1, size=(v_size, dim))
    W_out = rng.normal(0.0, 0.1, size=(v_size, dim))

    pairs: list[tuple[int, int]] = []
    counts = np.zeros(v_size, dtype=float)
    for line in corpus:
        ids = [w2i[w] for w in line.lower().split()]
        for i, c in enumerate(ids):
            counts[c] += 1.0
            for j in range(max(0, i - window), min(len(ids), i + window + 1)):
                if i != j:
                    pairs.append((c, ids[j]))

    probs = counts ** 0.75
    probs /= probs.sum()

    for _ in range(epochs):
        rng.shuffle(pairs)
        for c, o in pairs:
            v_c = W_in[c]
            u_o = W_out[o]
            sig_pos = _sigmoid(np.dot(v_c, u_o))
            g_pos = sig_pos - 1.0
            grad_vc = g_pos * u_o
            W_out[o] -= lr * g_pos * v_c

            negs = rng.choice(v_size, size=neg_k, p=probs)
            for neg in negs:
                if neg == o:
                    continue
                u_n = W_out[neg]
                sig_neg = _sigmoid(np.dot(v_c, u_n))
                grad_vc += sig_neg * u_n
                W_out[neg] -= lr * sig_neg * v_c
            W_in[c] -= lr * grad_vc

    return {w: W_in[w2i[w]] for w in i2w}


def solve_analogy(a: str, b: str, c: str, embeddings: dict[str, np.ndarray]) -> str:
    """Solve `a is to b as c is to ?` via cosine similarity to (b - a + c)."""
    target = embeddings[b] - embeddings[a] + embeddings[c]
    excluded = {a, b, c}
    best_word = ""
    best_sim = -1e9
    for w, vec in embeddings.items():
        if w in excluded:
            continue
        sim = cosine_similarity(target, vec)
        if sim > best_sim:
            best_sim = sim
            best_word = w
    return best_word
