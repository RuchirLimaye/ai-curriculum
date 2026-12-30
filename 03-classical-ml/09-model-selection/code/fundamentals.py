def kfold_indices(n: int, k: int) -> list[tuple[list[int], list[int]]]:
    if k < 2 or k > n:
        raise ValueError("Invalid k")
    folds = []
    for i in range(k):
        val = list(range(i * n // k, (i + 1) * n // k))
        val_set = set(val)
        tr = [idx for idx in range(n) if idx not in val_set]
        folds.append((tr, val))
    return folds
