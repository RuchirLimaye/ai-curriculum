import math
from .fundamentals import softmax
def scaled_dot_product_attention(Q: list[list[float]], K: list[list[float]], V: list[list[float]], causal: bool = False) -> list[list[float]]:
    T = len(Q)
    d_k = len(Q[0])
    scale = 1.0 / math.sqrt(d_k)
    out = []
    for i in range(T):
        scores = []
        for j in range(len(K)):
            if causal and j > i:
                scores.append(-1e9)
            else:
                scores.append(sum(Q[i][d] * K[j][d] for d in range(d_k)) * scale)
        weights = softmax(scores)
        d_v = len(V[0])
        out.append([sum(weights[j] * V[j][d] for j in range(len(V))) for d in range(d_v)])
    return out
