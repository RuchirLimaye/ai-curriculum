"""Reference solution."""
def explain_prediction(weights: list[float], x: list[float], expected_x: list[float]) -> dict:
    if not (len(weights) == len(x) == len(expected_x)) or not weights:
        raise ValueError("Invalid dimensions")
    phis = [w * (xi - exi) for w, xi, exi in zip(weights, x, expected_x)]
    top_idx = max(range(len(phis)), key=lambda i: abs(phis[i]))
    return {"phis": phis, "sum_phis": sum(phis), "top_feature": top_idx}
