def magnitude_prune(weights: list[float], sparsity: float) -> list[float]:
    if not (0.0 <= sparsity < 1.0):
        raise ValueError("sparsity must be in [0, 1)")
    if not weights:
        return []
    k = int(len(weights) * sparsity)
    if k == 0:
        return list(weights)
    thresh = sorted(abs(w) for w in weights)[k - 1]
    out, pruned = [], 0
    for w in weights:
        if abs(w) <= thresh and pruned < k:
            out.append(0.0); pruned += 1
        else:
            out.append(w)
    return out
