"""Track B: Hourly NYC Yellow Taxi demand forecasting with TimeSeriesSplit + Ridge."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import TimeSeriesSplit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.scratch import create_lag_features

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TAXI_CSV = REPO_ROOT / "_sources" / "datasets" / "2017_Yellow_Taxi_Trip_Data.csv"


def load_hourly_taxi_series(csv_path: Path | None = None, max_hours: int = 400) -> np.ndarray:
    """Load hourly trip counts from NYC Taxi CSV or synthetic diurnal fallback."""
    path = Path(csv_path) if csv_path else DEFAULT_TAXI_CSV
    if path.exists():
        df = pd.read_csv(path, usecols=["tpep_pickup_datetime"])
        dt = pd.to_datetime(df["tpep_pickup_datetime"], errors="coerce").dropna()
        hourly = dt.dt.floor("h").value_counts().sort_index()
        if len(hourly) >= 120:
            full_idx = pd.date_range(hourly.index.min(), hourly.index.max(), freq="h")
            series = hourly.reindex(full_idx, fill_value=0).to_numpy(dtype=float)
            return series[:max_hours]
    rng = np.random.default_rng(42)
    t = np.arange(max_hours, dtype=float)
    return 40.0 + 20.0 * np.sin(2.0 * np.pi * t / 24.0) + rng.normal(0, 3.0, size=max_hours)


def generate_forecast_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "taxi_hourly_forecast.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    series = load_hourly_taxi_series()
    X, y = create_lag_features(series, lags=[1, 2, 3, 24])
    tscv = TimeSeriesSplit(n_splits=4)
    last_tr, last_te = list(tscv.split(X))[-1]

    pipe = make_pipeline(StandardScaler(), Ridge(alpha=1.0)).fit(X[last_tr], y[last_tr])
    preds = pipe.predict(X[last_te])
    naive = X[last_te, 0]  # lag-1 persistence baseline

    ridge_rmse = float(np.sqrt(mean_squared_error(y[last_te], preds)))
    naive_rmse = float(np.sqrt(mean_squared_error(y[last_te], naive)))

    fig, ax = plt.subplots(figsize=(9, 4.0))
    ax.plot(y[last_te], label="Actual Hourly Trips", linewidth=1.8)
    ax.plot(preds, "--", label=f"Lag Ridge (RMSE={ridge_rmse:.2f})")
    ax.plot(naive, ":", label=f"Naive Persistence (RMSE={naive_rmse:.2f})")
    ax.set_xlabel("Test Hour Index")
    ax.set_ylabel("Hourly Trips")
    ax.set_title("NYC Taxi Hourly Demand: Chronological Walk-Forward Forecast")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_forecast_plot()
    print(f"Saved plot to {p}")
