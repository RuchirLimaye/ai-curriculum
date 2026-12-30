from .fundamentals import center_data
def covariance_matrix(X: list[list[float]]) -> list[list[float]]:
    Xc = center_data(X)
    n, d = len(Xc), len(Xc[0])
    if n < 2:
        raise ValueError("Need >= 2 samples")
    return [[sum(Xc[k][i] * Xc[k][j] for k in range(n)) / (n - 1) for j in range(d)] for i in range(d)]
