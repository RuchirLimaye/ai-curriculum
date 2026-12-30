"""Boss Fight starter: Arcade A9 Semantic Notes Search."""
import numpy as np


def rank_notes(
    query_vec: np.ndarray, note_vecs: np.ndarray, notes: list[str], top_k: int = 3
) -> list[tuple[int, float, str]]:
    """Return top_k (index, cosine_similarity, note_text) sorted descending."""
    raise NotImplementedError("Implement vectorized cosine similarity ranking here!")
