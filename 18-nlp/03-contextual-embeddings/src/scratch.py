"""Track A: Self-attention contextualization & cosine similarity search over notes (Arcade A9)."""
import numpy as np


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    x_max = np.max(x, axis=axis, keepdims=True)
    e = np.exp(x - x_max)
    return e / np.sum(e, axis=axis, keepdims=True)


def self_attention_contextualize(
    X: np.ndarray, W_q: np.ndarray, W_k: np.ndarray, W_v: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Compute contextualized token vectors and attention weights via scaled dot-product attention."""
    Q = X @ W_q
    K = X @ W_k
    V = X @ W_v
    d_k = K.shape[-1]
    scores = (Q @ K.T) / np.sqrt(d_k)
    attn = softmax(scores, axis=-1)
    return attn @ V, attn


def cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0.0 or nb == 0.0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def encode_sentence_contextual(
    tokens: list[str],
    static_embs: dict[str, np.ndarray],
    W_q: np.ndarray,
    W_k: np.ndarray,
    W_v: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (mean_pooled_vector, per_token_contextual_vectors)."""
    dim = next(iter(static_embs.values())).shape[0]
    X = np.stack([static_embs.get(t.lower(), np.zeros(dim)) for t in tokens])
    H, _ = self_attention_contextualize(X, W_q, W_k, W_v)
    return np.mean(H, axis=0), H


def search_notes(
    query: str,
    notes: list[str],
    static_embs: dict[str, np.ndarray],
    W_q: np.ndarray,
    W_k: np.ndarray,
    W_v: np.ndarray,
    top_k: int = 3,
) -> list[tuple[int, float, str]]:
    """Rank notes by cosine similarity to the contextualized query embedding (Arcade A9)."""
    q_vec, _ = encode_sentence_contextual(query.split(), static_embs, W_q, W_k, W_v)
    scored: list[tuple[int, float, str]] = []
    for idx, note in enumerate(notes):
        n_vec, _ = encode_sentence_contextual(note.split(), static_embs, W_q, W_k, W_v)
        scored.append((idx, cosine_sim(q_vec, n_vec), note))
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:top_k]
