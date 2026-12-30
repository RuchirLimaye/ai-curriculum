from .fundamentals import sq_dist
def kmeans(points: list[list[float]], k: int, iters: int = 20) -> tuple[list[list[float]], list[int]]:
    if k <= 0 or k > len(points):
        raise ValueError("Invalid k")
    centroids = [list(points[i]) for i in range(k)]
    assign = [0] * len(points)
    for _ in range(iters):
        assign = [min(range(k), key=lambda c: sq_dist(p, centroids[c])) for p in points]
        for c in range(k):
            cluster = [points[i] for i, a in enumerate(assign) if a == c]
            if cluster:
                centroids[c] = [sum(p[d] for p in cluster)/len(cluster) for d in range(len(points[0]))]
    return centroids, assign
