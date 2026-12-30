"""Track B: Bias-variance curve on 2017 NYC Yellow Taxi data with scikit-learn."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TAXI_CSV = REPO_ROOT / "_sources" / "datasets" / "2017_Yellow_Taxi_Trip_Data.csv"


def load_taxi_distance_fare(csv_path: Path | None = None, max_rows: int = 800):
    """Load (trip_distance, fare_amount) from NYC Taxi CSV or synthetic fallback."""
    path = Path(csv_path) if csv_path else DEFAULT_TAXI_CSV
    if path.exists():
        df = pd.read_csv(path)
        df = df[(df["trip_distance"] > 0.2) & (df["trip_distance"] < 25) & (df["fare_amount"] > 2.5)].copy()
        df = df.head(max_rows)
        X = df[["trip_distance"]].to_numpy(dtype=float)
        y = df["fare_amount"].to_numpy(dtype=float)
    else:
        rng = np.random.default_rng(42)
        dist = rng.uniform(0.5, 20.0, size=max_rows)
        y = 3.0 + 2.6 * dist + 0.03 * (dist ** 2) + rng.normal(0, 2.0, size=max_rows)
        X = dist.reshape(-1, 1)
    return train_test_split(X, y, test_size=0.25, random_state=42)


def generate_bias_variance_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "bias_variance_curve.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_taxi_distance_fare()
    # Use a small training slice so high-degree overfitting is dramatic and visible.
    X_tr_sub, y_tr_sub = X_tr[:40], y_tr[:40]

    degrees = list(range(1, 11))
    train_rmses, test_rmses = [], []
    for deg in degrees:
        pipe = make_pipeline(PolynomialFeatures(deg), StandardScaler(), LinearRegression())
        pipe.fit(X_tr_sub, y_tr_sub)
        train_rmses.append(float(np.sqrt(mean_squared_error(y_tr_sub, pipe.predict(X_tr_sub)))))
        test_rmses.append(float(np.sqrt(mean_squared_error(y_te, pipe.predict(X_te)))))

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.plot(degrees, train_rmses, "o-", label="Train RMSE (drops with capacity)")
    ax.plot(degrees, test_rmses, "s--", label="Test RMSE (U-curve)")
    ax.set_yscale("log")
    ax.set_xlabel("Polynomial Degree (Model Complexity)")
    ax.set_ylabel("RMSE (log scale)")
    ax.set_title("Bias-Variance Tradeoff on NYC Yellow Taxi Fares")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_bias_variance_plot()
    print(f"Saved plot to {p}")
