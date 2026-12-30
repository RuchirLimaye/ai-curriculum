def difference_in_means(treatments: list[int], outcomes: list[float]) -> float:
    t1 = [y for t, y in zip(treatments, outcomes) if t == 1]
    t0 = [y for t, y in zip(treatments, outcomes) if t == 0]
    if not t1 or not t0:
        raise ValueError("Need both treated and control units")
    return sum(t1) / len(t1) - sum(t0) / len(t0)
