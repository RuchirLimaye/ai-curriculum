def transformer_block_params(d_model: int, d_ff: int | None = None) -> int:
    if d_ff is None:
        d_ff = 4 * d_model
    return 4 * d_model * d_model + 2 * d_model * d_ff

import math

def rope_rotate_pair(x0: float, x1: float, pos: int, dim_idx: int, d_model: int, base: float = 10000.0) -> tuple[float, float]:
    theta = pos / (base ** (2.0 * dim_idx / d_model))
    c, s = math.cos(theta), math.sin(theta)
    return (x0 * c - x1 * s, x0 * s + x1 * c)

def gqa_kv_compression_ratio(num_q_heads: int, num_kv_heads: int) -> float:
    if num_q_heads <= 0 or num_kv_heads <= 0 or num_q_heads % num_kv_heads != 0:
        raise ValueError("num_q_heads must be a positive multiple of num_kv_heads")
    return num_q_heads / num_kv_heads

def moe_topk_route(router_logits: list[float], k: int = 2) -> list[tuple[int, float]]:
    if k <= 0 or k > len(router_logits):
        raise ValueError("Invalid top-k")
    top = sorted(enumerate(router_logits), key=lambda t: t[1], reverse=True)[:k]
    m = max(v for _, v in top)
    exps = [math.exp(v - m) for _, v in top]
    s = sum(exps)
    return [(idx, e / s) for (idx, _), e in zip(top, exps)]
