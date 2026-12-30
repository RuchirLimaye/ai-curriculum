import math
def softmax_ce_loss_and_grad(logits: list[float], target_idx: int) -> tuple[float, list[float]]:
    if not (0 <= target_idx < len(logits)):
        raise ValueError("Invalid target index")
    m = max(logits)
    exps = [math.exp(z - m) for z in logits]
    s = sum(exps)
    probs = [e / s for e in exps]
    loss = -math.log(max(probs[target_idx], 1e-15))
    grad = [p - (1.0 if i == target_idx else 0.0) for i, p in enumerate(probs)]
    return loss, grad
