"""Track B: GridSearchCV & RandomizedSearchCV inside leak-free Pipelines on NYC Taxi data."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TAXI_CSV = REPO_ROOT / "_sources" / "datasets" / "2017_Yellow_Taxi_Trip_Data.csv"


def load_taxi_cv_data(csv_path: Path | None = None, max_rows: int = 2000):
    path = Path(csv_path) if csv_path else DEFAULT_TAXI_CSV
    if path.exists():
        df = pd.read_csv(path)
        df = df[(df["payment_type"] == 1) & (df["fare_amount"] > 0) & (df["trip_distance"] > 0)].copy()
        df = df.head(max_rows)
        X = df[["trip_distance", "fare_amount", "passenger_count"]].to_numpy(dtype=float)
        y = df["tip_amount"].to_numpy(dtype=float)
    else:
        rng = np.random.default_rng(42)
        dist = rng.uniform(0.5, 15.0, size=600)
        fare = 2.5 + 2.5 * dist + rng.normal(0, 1.5, size=600)
        pax = rng.integers(1, 5, size=600)
        y = 0.2 * fare + rng.normal(0, 0.5, size=600)
        X = np.column_stack([dist, fare, pax])
    return train_test_split(X, y, test_size=0.25, random_state=42)


def generate_cv_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "cv_model_selection.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_taxi_cv_data()
    alphas = np.logspace(-2, 4, 20)
    pipe = Pipeline([("scaler", StandardScaler()), ("ridge", Ridge())])
    gs = GridSearchCV(
        pipe,
        param_grid={"ridge__alpha": alphas},
        cv=5,
        scoring="neg_root_mean_squared_error",
    ).fit(X_tr, y_tr)

    mean_rmse = -gs.cv_results_["mean_test_score"]
    std_rmse = gs.cv_results_["std_test_score"]

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.semilogx(alphas, mean_rmse, "o-", label="5-Fold CV RMSE")
    ax.fill_between(alphas, mean_rmse - std_rmse, mean_rmse + std_rmse, alpha=0.2)
    ax.axvline(gs.best_params_["ridge__alpha"], color="r", linestyle="--", label=f"Best alpha={gs.best_params_['ridge__alpha']:.2f}")
    ax.set_xlabel("Ridge alpha (log scale)")
    ax.set_ylabel("5-Fold CV RMSE ($)")
    ax.set_title("Leak-Free Pipeline GridSearchCV on NYC Taxi Data")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_cv_plot()
    print(f"Saved plot to {p}")
