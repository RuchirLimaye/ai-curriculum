from .fundamentals import two_tower_scores
def top_k_recommend(user_vec: list[float], item_vecs: list[list[float]], k: int) -> list[int]:
    if k < 0:
        raise ValueError("k must be >= 0")
    scores = two_tower_scores(user_vec, item_vecs)
    return sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
