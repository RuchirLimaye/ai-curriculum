def brier_score(y_true: list[int], y_prob: list[float]) -> float:
    if len(y_true) != len(y_prob) or not y_true:
        raise ValueError("Invalid inputs")
    return sum((p - y) ** 2 for y, p in zip(y_true, y_prob)) / len(y_true)
