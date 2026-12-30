"""AdamW optimizer in pure Python."""
from __future__ import annotations
import math
from typing import List

class AdamW:
    def __init__(self, params: List[float], lr: float = 1e-2, betas: tuple[float, float] = (0.9, 0.999), eps: float = 1e-8, weight_decay: float = 0.01):
        self.params = list(params)
        self.lr = lr
        self.b1, self.b2 = betas
        self.eps = eps
        self.wd = weight_decay
        self.m = [0.0] * len(params)
        self.v = [0.0] * len(params)
        self.t = 0

    def step(self, grads: List[float]) -> List[float]:
        if len(grads) != len(self.params):
            raise ValueError("Gradient length mismatch")
        self.t += 1
        for i, g in enumerate(grads):
            self.m[i] = self.b1 * self.m[i] + (1.0 - self.b1) * g
            self.v[i] = self.b2 * self.v[i] + (1.0 - self.b2) * (g * g)
            m_hat = self.m[i] / (1.0 - self.b1 ** self.t)
            v_hat = self.v[i] / (1.0 - self.b2 ** self.t)
            self.params[i] *= (1.0 - self.lr * self.wd)
            self.params[i] -= self.lr * m_hat / (math.sqrt(v_hat) + self.eps)
        return list(self.params)
