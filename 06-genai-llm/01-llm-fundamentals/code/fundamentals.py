import math
def perplexity(token_probs: list[float]) -> float:
    if not token_probs or any(p <= 0.0 or p > 1.0 for p in token_probs):
        raise ValueError("Probabilities must be in (0, 1]")
    avg_nll = -sum(math.log(p) for p in token_probs) / len(token_probs)
    return math.exp(avg_nll)
