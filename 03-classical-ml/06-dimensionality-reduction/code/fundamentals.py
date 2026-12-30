def center_data(X: list[list[float]]) -> list[list[float]]:
    if not X:
        raise ValueError("Empty matrix")
    n, d = len(X), len(X[0])
    means = [sum(X[i][j] for i in range(n)) / n for j in range(d)]
    return [[X[i][j] - means[j] for j in range(d)] for i in range(n)]
