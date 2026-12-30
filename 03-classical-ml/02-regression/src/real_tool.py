"""Track B: scikit-learn Ridge/Lasso on 2017 NYC Yellow Taxi data + diagnostics."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Lasso, Ridge
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TAXI_CSV = REPO_ROOT / "_sources" / "datasets" / "2017_Yellow_Taxi_Trip_Data.csv"


def load_taxi_features(csv_path: Path | None = None):
    """Load legal pre-tip features from NYC Yellow Taxi CSV (or synthetic fallback)."""
    path = Path(csv_path) if csv_path else DEFAULT_TAXI_CSV
    if path.exists():
        df = pd.read_csv(path)
        df = df[(df["payment_type"] == 1) & (df["fare_amount"] > 0) & (df["trip_distance"] > 0)].copy()
        X = df[["trip_distance", "fare_amount", "passenger_count"]].to_numpy(dtype=float)
        y = df["tip_amount"].to_numpy(dtype=float)
    else:
        rng = np.random.default_rng(42)
        dist = rng.uniform(0.5, 15.0, size=600)
        fare = 2.5 + 2.5 * dist + rng.normal(0, 1.5, size=600)
        pax = rng.integers(1, 5, size=600)
        y = 0.2 * fare + rng.normal(0, 0.5, size=600)
        X = np.column_stack([dist, fare, pax])
    return train_test_split(X, y, test_size=0.2, random_state=42)


def generate_taxi_plots(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "residuals_and_shrinkage.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_taxi_features()
    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_tr)
    X_te_s = scaler.transform(X_te)

    model = Ridge(alpha=len(X_tr_s) * 0.01).fit(X_tr_s, y_tr)
    preds = model.predict(X_te_s)

    alphas = np.logspace(-3, 2, 30)
    ridge_coefs = [Ridge(alpha=len(X_tr_s) * a).fit(X_tr_s, y_tr).coef_ for a in alphas]
    lasso_coefs = [Lasso(alpha=a, max_iter=5000).fit(X_tr_s, y_tr).coef_ for a in alphas]

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].scatter(y_te, preds, alpha=0.25, s=10)
    lim = min(float(np.percentile(y_te, 99)), 20.0)
    axes[0].plot([0, lim], [0, lim], "r--", label="Perfect Oracle")
    axes[0].set_xlim(0, lim)
    axes[0].set_ylim(0, lim)
    axes[0].set_xlabel("Actual Tip ($)")
    axes[0].set_ylabel("Predicted Tip ($)")
    axes[0].set_title("NYC Taxi Tip Oracle (Test Set)")
    axes[0].legend()

    names = ["trip_distance", "fare_amount", "passenger_count"]
    for j, name in enumerate(names):
        axes[1].plot(alphas, [c[j] for c in ridge_coefs], "-", label=f"Ridge: {name}")
        axes[1].plot(alphas, [c[j] for c in lasso_coefs], "--", label=f"Lasso: {name}")
    axes[1].set_xscale("log")
    axes[1].axhline(0, color="black", linewidth=0.6)
    axes[1].set_xlabel("Regularization lambda")
    axes[1].set_ylabel("Weight")
    axes[1].set_title("Ridge (smooth) vs Lasso (exact zero)")
    axes[1].legend(fontsize=7, ncol=2)

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_taxi_plots()
    print(f"Saved plot to {p}")
