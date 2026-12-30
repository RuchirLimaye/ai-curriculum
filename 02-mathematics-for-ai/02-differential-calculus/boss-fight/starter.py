"""Boss Fight starter: 3-stage scalar chain rule."""
import numpy as np


def three_stage_chain(
    x: float, w2: float, b2: float, w3: float, b3: float, y_true: float
) -> tuple[float, dict[str, float]]:
    """Return (loss, {'dw2': ..., 'db2': ..., 'dw3': ..., 'db3': ...}) for
    L = 0.5 * (sigmoid(w3 * tanh(w2 * x + b2) + b3) - y_true)^2.
    """
    raise NotImplementedError("Implement forward pass and reverse-mode chain rule!")
