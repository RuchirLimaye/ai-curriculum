def majority_baseline(labels: list[int]) -> int:
    if not labels:
        raise ValueError("Empty labels")
    return max(set(labels), key=labels.count)
