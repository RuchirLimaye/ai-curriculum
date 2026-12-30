def gini_impurity(labels: list[int]) -> float:
    if not labels:
        return 0.0
    n = len(labels)
    counts = {c: labels.count(c) for c in set(labels)}
    return 1.0 - sum((c / n) ** 2 for c in counts.values())
