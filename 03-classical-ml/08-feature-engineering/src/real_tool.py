"""Track B: Feature engineering with ColumnTransformer on NYC Yellow Taxi data."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TAXI_CSV = REPO_ROOT / "_sources" / "datasets" / "2017_Yellow_Taxi_Trip_Data.csv"


def load_taxi_engineered_df(csv_path: Path | None = None, max_rows: int = 3000):
    """Return (X_train_df, X_test_df, y_train, y_test) with raw & engineered features."""
    path = Path(csv_path) if csv_path else DEFAULT_TAXI_CSV
    if path.exists():
        df = pd.read_csv(path)
        df = df[(df["payment_type"] == 1) & (df["fare_amount"] > 0) & (df["trip_distance"] > 0)].copy()
        df = df.head(max_rows)
        pickup = pd.to_datetime(df["tpep_pickup_datetime"], errors="coerce")
        dropoff = pd.to_datetime(df["tpep_dropoff_datetime"], errors="coerce")
        duration = (dropoff - pickup).dt.total_seconds().fillna(600.0).clip(60.0, 7200.0) / 60.0
        hour = pickup.dt.hour.fillna(12).to_numpy(dtype=float)
        feat_df = pd.DataFrame({
            "trip_distance": df["trip_distance"].to_numpy(dtype=float),
            "fare_amount": df["fare_amount"].to_numpy(dtype=float),
            "duration_min": duration.to_numpy(dtype=float),
            "hour_sin": np.sin(2.0 * np.pi * hour / 24.0),
            "hour_cos": np.cos(2.0 * np.pi * hour / 24.0),
            "RatecodeID": df["RatecodeID"].to_numpy(dtype=int),
        })
        y = df["tip_amount"].to_numpy(dtype=float)
    else:
        rng = np.random.default_rng(42)
        n = 800
        dist = rng.uniform(0.5, 15.0, size=n)
        dur = 3.0 + 3.5 * dist + rng.normal(0, 2.0, size=n)
        fare = 2.5 + 2.5 * dist + rng.normal(0, 1.5, size=n)
        hour = rng.integers(0, 24, size=n)
        rate = rng.choice([1, 2], size=n, p=[0.9, 0.1])
        y = 0.2 * fare + 0.15 * np.sin(2.0 * np.pi * hour / 24.0) + rng.normal(0, 0.5, size=n)
        feat_df = pd.DataFrame({
            "trip_distance": dist,
            "fare_amount": fare,
            "duration_min": dur,
            "hour_sin": np.sin(2.0 * np.pi * hour / 24.0),
            "hour_cos": np.cos(2.0 * np.pi * hour / 24.0),
            "RatecodeID": rate,
        })
    return train_test_split(feat_df, y, test_size=0.25, random_state=42)


def generate_fe_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "feature_engineering_impact.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_taxi_engineered_df()

    raw_pipe = Pipeline([
        ("scaler", StandardScaler()),
        ("reg", Ridge(alpha=10.0)),
    ]).fit(X_tr[["trip_distance"]], y_tr)
    raw_rmse = float(np.sqrt(mean_squared_error(y_te, raw_pipe.predict(X_te[["trip_distance"]]))))

    pre = ColumnTransformer([
        ("num", StandardScaler(), ["trip_distance", "fare_amount", "duration_min", "hour_sin", "hour_cos"]),
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["RatecodeID"]),
    ])
    eng_pipe = Pipeline([("pre", pre), ("reg", Ridge(alpha=10.0))]).fit(X_tr, y_tr)
    eng_rmse = float(np.sqrt(mean_squared_error(y_te, eng_pipe.predict(X_te))))

    fig, ax = plt.subplots(figsize=(6.5, 4.0))
    ax.bar(["Distance Only", "Engineered + Cyclical + OHE"], [raw_rmse, eng_rmse], color=["#888", "#2b7bba"])
    ax.set_ylabel("Test RMSE ($)")
    ax.set_title("NYC Taxi Tip Prediction: Feature Engineering Impact")
    for i, v in enumerate([raw_rmse, eng_rmse]):
        ax.text(i, v + 0.03, f"{v:.3f}", ha="center", fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_fe_plot()
    print(f"Saved plot to {p}")
