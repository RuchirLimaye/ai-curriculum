"""Boss Fight starter: Vector Analogy Solver."""
import numpy as np


def find_nearest_analogy(a: str, b: str, c: str, embeddings: dict[str, np.ndarray]) -> str:
    """Return word d maximizing cosine_similarity(b - a + c, d), with d not in {a, b, c}."""
    raise NotImplementedError("Implement cosine-based vector analogy solver here!")
