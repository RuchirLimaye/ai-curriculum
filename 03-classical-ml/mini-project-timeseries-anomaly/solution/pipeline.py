"""Reference solution."""
import math

def forecast_and_flag(series: list[float], alpha: float = 0.3, window: int = 5, z_thresh: float = 2.5) -> dict:
    if not series or window < 2:
        raise ValueError("Invalid inputs")
    preds = [series[0]]
    for x in series[1:]:
        preds.append(alpha * x + (1.0 - alpha) * preds[-1])
    anomalies = []
    for i in range(window, len(series)):
        w = series[i - window:i]
        mu = sum(w) / window
        std = math.sqrt(sum((v - mu) ** 2 for v in w) / window)
        if std > 1e-12 and abs(series[i] - mu) / std > z_thresh:
            anomalies.append(i)
    return {"next_forecast": preds[-1], "anomalies": anomalies}
