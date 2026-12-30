from .fundamentals import gcn_normalized_adj
def gcn_aggregate(adj: list[list[float]], features: list[list[float]]) -> list[list[float]]:
    norm_a = gcn_normalized_adj(adj)
    n, d = len(features), len(features[0])
    return [[sum(norm_a[i][k] * features[k][j] for k in range(n)) for j in range(d)] for i in range(n)]
