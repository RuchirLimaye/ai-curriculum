"""1D derivatives and activation functions."""
from __future__ import annotations
import math
from typing import Callable

def sigmoid(z: float) -> float:
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    ez = math.exp(z)
    return ez / (1.0 + ez)

def sigmoid_grad(z: float) -> float:
    s = sigmoid(z)
    return s * (1.0 - s)

def central_diff(f: Callable[[float], float], x: float, h: float = 1e-5) -> float:
    if h <= 0:
        raise ValueError("Step size h must be positive")
    return (f(x + h) - f(x - h)) / (2.0 * h)
