from .fundamentals import softmax_ce_loss_and_grad
def check_softmax_ce_grad(logits: list[float], target_idx: int, h: float = 1e-5) -> float:
    _, exact = softmax_ce_loss_and_grad(logits, target_idx)
    max_err = 0.0
    for i in range(len(logits)):
        lp = list(logits); lm = list(logits)
        lp[i] += h; lm[i] -= h
        num = (softmax_ce_loss_and_grad(lp, target_idx)[0] - softmax_ce_loss_and_grad(lm, target_idx)[0]) / (2.0 * h)
        max_err = max(max_err, abs(num - exact[i]))
    return max_err
