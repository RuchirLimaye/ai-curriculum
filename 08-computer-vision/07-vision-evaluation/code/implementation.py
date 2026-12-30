def average_precision_11pt(precisions: list[float], recalls: list[float]) -> float:
    if len(precisions) != len(recalls) or not precisions:
        raise ValueError("Invalid PR curve")
    ap = 0.0
    for t in [i / 10.0 for i in range(11)]:
        p_vals = [p for p, r in zip(precisions, recalls) if r >= t]
        ap += max(p_vals) if p_vals else 0.0
    return ap / 11.0
