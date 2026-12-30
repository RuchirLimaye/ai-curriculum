"""Track A: Attention step and Beam Search decoder from scratch in NumPy."""
from typing import Callable
import numpy as np


def softmax(x: np.ndarray) -> np.ndarray:
    e = np.exp(x - np.max(x))
    return e / np.sum(e)


def attention_step(dec_state: np.ndarray, enc_states: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute dot-product attention context vector and alignment weights.

    dec_state: (D,), enc_states: (T_src, D)
    Returns (context_vec (D,), weights (T_src,)).
    """
    scores = enc_states @ dec_state / np.sqrt(enc_states.shape[1])
    weights = softmax(scores)
    context = weights @ enc_states
    return context, weights


def beam_search(
    step_log_probs_fn: Callable[[list[int]], np.ndarray],
    start_id: int,
    eos_id: int,
    beam_width: int = 3,
    max_len: int = 10,
    length_penalty: float = 0.0,
) -> tuple[list[int], float]:
    """Find highest-scoring token sequence using Beam Search."""
    beams: list[tuple[list[int], float, bool]] = [([start_id], 0.0, False)]

    for _ in range(max_len):
        candidates: list[tuple[list[int], float, bool]] = []
        for seq, score, done in beams:
            if done:
                candidates.append((seq, score, True))
                continue
            log_probs = step_log_probs_fn(seq)
            top_ids = np.argsort(log_probs)[-beam_width:][::-1]
            for tid in top_ids:
                tid_int = int(tid)
                new_seq = seq + [tid_int]
                new_score = score + float(log_probs[tid_int])
                candidates.append((new_seq, new_score, tid_int == eos_id))

        def rank_key(item: tuple[list[int], float, bool]) -> float:
            seq_len = max(1, len(item[0]) - 1)
            return item[1] / (seq_len ** length_penalty) if length_penalty > 0 else item[1]

        candidates.sort(key=rank_key, reverse=True)
        beams = candidates[:beam_width]
        if all(b[2] for b in beams):
            break

    best_seq, best_score, _ = beams[0]
    return best_seq, best_score
