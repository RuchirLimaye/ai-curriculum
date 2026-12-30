def two_tower_scores(user_vec: list[float], item_vecs: list[list[float]]) -> list[float]:
    return [sum(u * v for u, v in zip(user_vec, iv)) for iv in item_vecs]
