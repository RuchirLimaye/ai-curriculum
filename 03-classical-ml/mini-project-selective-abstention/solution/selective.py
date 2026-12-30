"""Reference solution."""
def evaluate_selective(y_true: list[int], probs: list[float], threshold: float = 0.8) -> dict:
    if len(y_true) != len(probs) or not y_true:
        raise ValueError("Invalid inputs")
    accepted = [(y, 1 if p >= threshold else 0) for y, p in zip(y_true, probs) if p >= threshold or (1.0 - p) >= threshold]
    coverage = len(accepted) / len(y_true)
    sel_acc = sum(1 for y, yh in accepted if y == yh) / len(accepted) if accepted else 1.0
    return {"coverage": coverage, "selective_accuracy": sel_acc}
