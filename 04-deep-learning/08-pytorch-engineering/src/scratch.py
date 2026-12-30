"""Track A: Gradient accumulation, global L2 grad clipping, and FP16 loss scaling."""
import numpy as np


def accumulate_microbatch_grads(microbatch_grads: list[list[np.ndarray]]) -> list[np.ndarray]:
    """Average parameter gradients across K micro-batches."""
    k = len(microbatch_grads)
    assert k > 0
    num_params = len(microbatch_grads[0])
    accum = [np.zeros_like(microbatch_grads[0][i]) for i in range(num_params)]
    for grads in microbatch_grads:
        for i, g in enumerate(grads):
            accum[i] += g / k
    return accum


def clip_grad_norm_scratch(grads: list[np.ndarray], max_norm: float, eps: float = 1e-6):
    """Global L2 gradient norm clipping matching torch.nn.utils.clip_grad_norm_."""
    total_sq = sum(float(np.sum(g ** 2)) for g in grads)
    total_norm = float(np.sqrt(total_sq))
    clip_coef = max_norm / (total_norm + eps)
    if clip_coef < 1.0:
        clipped = [g * clip_coef for g in grads]
    else:
        clipped = [g.copy() for g in grads]
    return clipped, total_norm


def simulate_fp16_loss_scaling(grad_fp32: float, scale: float = 1024.0) -> tuple[float, float]:
    """Compare unscaled vs scaled FP16 gradient representation."""
    unscaled_fp16 = float(np.float16(grad_fp32))
    scaled_fp16 = float(np.float16(grad_fp32 * scale)) / scale
    return unscaled_fp16, scaled_fp16
