"""Gradient descent and cosine learning-rate schedule."""
from __future__ import annotations
import math

def gd_step(x: float, grad: float, lr: float) -> float:
    if lr <= 0:
        raise ValueError("lr must be positive")
    return x - lr * grad

def cosine_lr(step: int, total_steps: int, max_lr: float, min_lr: float = 0.0, warmup_steps: int = 0) -> float:
    if total_steps <= 0 or step < 0:
        raise ValueError("Invalid step schedule parameters")
    if step < warmup_steps and warmup_steps > 0:
        return max_lr * (step + 1) / warmup_steps
    progress = min(1.0, max(0.0, (step - warmup_steps) / max(1, total_steps - warmup_steps)))
    return min_lr + 0.5 * (max_lr - min_lr) * (1.0 + math.cos(math.pi * progress))
