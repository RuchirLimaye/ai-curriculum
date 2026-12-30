from .fundamentals import difference, autocorrelation, smape
from .implementation import simple_exp_smoothing, detect_rolling_anomalies

if __name__ == "__main__":
    series = [10.0, 10.2, 9.8, 10.1, 10.0, 25.0, 10.1]
    print({
        "lag1_acf": round(autocorrelation(series, 1), 4),
        "ses_last": round(simple_exp_smoothing(series, 0.4)[-1], 4),
        "anomalies": detect_rolling_anomalies(series, window=5, z_thresh=2.5),
        "smape_zero_safe": smape([0.0, 10.0], [0.0, 12.0]),
    })
