"""Track B: Calibrating an overconfident GaussianNB with CalibratedClassifierCV."""
from pathlib import Path
from sklearn.calibration import CalibratedClassifierCV, calibration_curve
from sklearn.datasets import make_classification
from sklearn.metrics import brier_score_loss
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB

from src.scratch import expected_calibration_error


def load_overconfident_dataset(seed: int = 42):
    """Create dataset with redundant/correlated features that make Naive Bayes overconfident."""
    X, y = make_classification(
        n_samples=2500, n_features=12, n_informative=4, n_redundant=8, random_state=seed
    )
    return train_test_split(X, y, test_size=0.3, random_state=seed, stratify=y)


def generate_calibration_plot(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "reliability_diagram.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_overconfident_dataset()
    nb = GaussianNB().fit(X_tr, y_tr)
    cal_nb = CalibratedClassifierCV(GaussianNB(), method="isotonic", cv=5).fit(X_tr, y_tr)

    p_raw = nb.predict_proba(X_te)[:, 1]
    p_cal = cal_nb.predict_proba(X_te)[:, 1]

    pt_raw, pp_raw = calibration_curve(y_te, p_raw, n_bins=10)
    pt_cal, pp_cal = calibration_curve(y_te, p_cal, n_bins=10)

    bs_raw, bs_cal = brier_score_loss(y_te, p_raw), brier_score_loss(y_te, p_cal)
    ece_raw = expected_calibration_error(y_te, p_raw, n_bins=10)
    ece_cal = expected_calibration_error(y_te, p_cal, n_bins=10)

    fig, ax = plt.subplots(figsize=(6.5, 5.0))
    ax.plot([0, 1], [0, 1], "k--", label="Perfect Calibration")
    ax.plot(pp_raw, pt_raw, "o-", label=f"Raw GaussianNB (BS={bs_raw:.3f}, ECE={ece_raw:.3f})")
    ax.plot(pp_cal, pt_cal, "s-", label=f"Isotonic Calibrated (BS={bs_cal:.3f}, ECE={ece_cal:.3f})")
    ax.set_xlabel("Mean Predicted Probability")
    ax.set_ylabel("Fraction of Positives")
    ax.set_title("Reliability Diagram: Fixing Overconfident Naive Bayes")
    ax.legend(fontsize=8.5)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_calibration_plot()
    print(f"Saved plot to {p}")
