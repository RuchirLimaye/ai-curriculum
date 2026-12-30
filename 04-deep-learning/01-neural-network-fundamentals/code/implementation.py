from .fundamentals import relu
def mlp_forward(x: list[float], layers: list[tuple[list[list[float]], list[float]]]) -> list[float]:
    h = list(x)
    for idx, (W, b) in enumerate(layers):
        z = [sum(h[i] * W[i][j] for i in range(len(h))) + b[j] for j in range(len(b))]
        h = [relu(v) for v in z] if idx < len(layers) - 1 else z
    return h
