"""Track B: Permutation Importance & PDP on NYC Yellow Taxi data."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import partial_dependence, permutation_importance
from sklearn.model_selection import train_test_split

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TAXI_CSV = REPO_ROOT / "_sources" / "datasets" / "2017_Yellow_Taxi_Trip_Data.csv"


def load_taxi_xai_data(csv_path: Path | None = None, max_rows: int = 1500):
    rng = np.random.default_rng(42)
    path = Path(csv_path) if csv_path else DEFAULT_TAXI_CSV
    if path.exists():
        df = pd.read_csv(path)
        df = df[(df["payment_type"] == 1) & (df["fare_amount"] > 0) & (df["trip_distance"] > 0)].copy()
        df = df.head(max_rows)
        X = np.column_stack([
            df["trip_distance"].to_numpy(dtype=float),
            df["fare_amount"].to_numpy(dtype=float),
            df["passenger_count"].to_numpy(dtype=float),
            rng.normal(0, 1, size=len(df)),
        ])
        y = df["tip_amount"].to_numpy(dtype=float)
    else:
        n = 600
        dist = rng.uniform(0.5, 15.0, size=n)
        fare = 2.5 + 2.5 * dist + rng.normal(0, 1.5, size=n)
        pax = rng.integers(1, 5, size=n)
        noise_feat = rng.normal(0, 1, size=n)
        y = 0.2 * fare + rng.normal(0, 0.5, size=n)
        X = np.column_stack([dist, fare, pax, noise_feat])
    feature_names = ["trip_distance", "fare_amount", "passenger_count", "noise_distractor"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42)
    return X_tr, X_te, y_tr, y_te, feature_names


def generate_xai_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "xai_permutation_and_pdp.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te, names = load_taxi_xai_data()
    rf = RandomForestRegressor(n_estimators=80, max_depth=8, random_state=42).fit(X_tr, y_tr)
    perm = permutation_importance(
        rf, X_te, y_te, n_repeats=10, random_state=42, scoring="neg_mean_squared_error"
    )
    pdp_res = partial_dependence(rf, X_te, features=[1], grid_resolution=30)

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    order = np.argsort(perm.importances_mean)
    axes[0].barh([names[i] for i in order], perm.importances_mean[order])
    axes[0].set_xlabel("MSE Increase when Shuffled")
    axes[0].set_title("Test-Set Permutation Importance")

    axes[1].plot(pdp_res["grid_values"][0], pdp_res["average"][0], linewidth=2)
    axes[1].set_xlabel("fare_amount ($)")
    axes[1].set_ylabel("Partial Dependence (Predicted Tip $)")
    axes[1].set_title("1D PDP: Effect of Fare on Tip")
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_xai_plot()
    print(f"Saved plot to {p}")
