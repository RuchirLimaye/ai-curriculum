import math
def cosine_verify(emb_a: list[float], emb_b: list[float], threshold: float = 0.75) -> tuple[bool, float]:
    na = math.sqrt(sum(x * x for x in emb_a))
    nb = math.sqrt(sum(x * x for x in emb_b))
    if na == 0.0 or nb == 0.0 or len(emb_a) != len(emb_b):
        raise ValueError("Invalid speaker embeddings")
    sim = sum(a * b for a, b in zip(emb_a, emb_b)) / (na * nb)
    return sim >= threshold, sim
