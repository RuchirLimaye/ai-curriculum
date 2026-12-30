def mse(y_true: list[float], y_pred: list[float]) -> float:
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("Invalid predictions")
    return sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / len(y_true)
