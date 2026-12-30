def cohen_kappa(y1: list[int], y2: list[int]) -> float:
    if len(y1) != len(y2) or not y1:
        raise ValueError("Invalid label lists")
    n = len(y1)
    po = sum(a == b for a, b in zip(y1, y2)) / n
    classes = set(y1) | set(y2)
    pe = sum((y1.count(c) / n) * (y2.count(c) / n) for c in classes)
    return 1.0 if pe == 1.0 else (po - pe) / (1.0 - pe)
