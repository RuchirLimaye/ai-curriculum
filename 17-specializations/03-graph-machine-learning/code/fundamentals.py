import math
def gcn_normalized_adj(adj: list[list[float]]) -> list[list[float]]:
    n = len(adj)
    if n == 0 or any(len(r) != n for r in adj):
        raise ValueError("Adjacency must be non-empty square")
    a_hat = [[adj[i][j] + (1.0 if i == j else 0.0) for j in range(n)] for i in range(n)]
    deg = [sum(row) for row in a_hat]
    return [[a_hat[i][j] / math.sqrt(deg[i] * deg[j]) if deg[i] > 0 and deg[j] > 0 else 0.0 for j in range(n)] for i in range(n)]
