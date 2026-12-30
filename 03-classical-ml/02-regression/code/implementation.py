def fit_linear_gd(xs: list[float], ys: list[float], lr: float = 0.05, epochs: int = 400, l2: float = 0.0) -> tuple[float, float]:
    if len(xs) != len(ys) or not xs:
        raise ValueError("Invalid data")
    w, b, n = 0.0, 0.0, len(xs)
    for _ in range(epochs):
        dw = sum(2.0 * ((w * x + b) - y) * x for x, y in zip(xs, ys)) / n + 2.0 * l2 * w
        db = sum(2.0 * ((w * x + b) - y) for x, y in zip(xs, ys)) / n
        w -= lr * dw
        b -= lr * db
    return w, b
