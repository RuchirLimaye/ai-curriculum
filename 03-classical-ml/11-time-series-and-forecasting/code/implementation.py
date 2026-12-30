"""Simple exponential smoothing, AR(1) fit, and rolling z-score anomaly detector."""
from __future__ import annotations
import math

def simple_exp_smoothing(xs: list[float], alpha: float = 0.3) -> list[float]:
    if not xs or not (0.0 < alpha <= 1.0):
        raise ValueError("Invalid series or alpha")
    preds = [xs[0]]
    for x in xs[1:]:
        preds.append(alpha * x + (1.0 - alpha) * preds[-1])
    return preds

def detect_rolling_anomalies(xs: list[float], window: int = 5, z_thresh: float = 2.5) -> list[int]:
    if window < 2 or z_thresh <= 0:
        raise ValueError("Invalid window or threshold")
    anomalies = []
    for i in range(window, len(xs)):
        win = xs[i - window:i]
        mu = sum(win) / window
        std = math.sqrt(sum((v - mu) ** 2 for v in win) / window)
        if std > 1e-12 and abs(xs[i] - mu) / std > z_thresh:
            anomalies.append(i)
    return anomalies
