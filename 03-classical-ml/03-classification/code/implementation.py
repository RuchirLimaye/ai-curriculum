from .fundamentals import sigmoid
def fit_logistic_1d(xs: list[float], ys: list[int], lr: float = 0.2, epochs: int = 300) -> tuple[float, float]:
    w, b, n = 0.0, 0.0, len(xs)
    for _ in range(epochs):
        dw = sum((sigmoid(w * x + b) - y) * x for x, y in zip(xs, ys)) / n
        db = sum((sigmoid(w * x + b) - y) for x, y in zip(xs, ys)) / n
        w -= lr * dw; b -= lr * db
    return w, b

def knn_predict(train_pts: list[tuple[list[float], int]], query: list[float], k: int = 3) -> int:
    if k <= 0 or k > len(train_pts):
        raise ValueError("Invalid k")
    dists = sorted(((sum((a - b) ** 2 for a, b in zip(pt, query)), lbl) for pt, lbl in train_pts), key=lambda t: t[0])
    votes = [lbl for _, lbl in dists[:k]]
    return max(set(votes), key=votes.count)
