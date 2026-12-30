from .fundamentals import expected_calibration_error
from .implementation import selective_predict, conformal_quantile
if __name__ == "__main__":
    print({
        "ece": round(expected_calibration_error([1, 1, 0, 1], [0.95, 0.92, 0.91, 0.94], n_bins=5), 4),
        "selective": selective_predict([0.95, 0.55, 0.10], threshold=0.8),
        "conformal_q90": conformal_quantile([0.1, 0.2, 0.3, 0.4, 0.8], alpha=0.1),
    })
