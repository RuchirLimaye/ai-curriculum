"""Track B: ROC vs Precision-Recall curves on 95:5 imbalanced classification."""
from pathlib import Path
from sklearn.datasets import make_classification
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_recall_curve,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


def load_imbalanced_fraud_data(seed: int = 42):
    X, y = make_classification(
        n_samples=2000,
        n_features=12,
        n_informative=6,
        weights=[0.95, 0.05],
        flip_y=0.01,
        random_state=seed,
    )
    return train_test_split(X, y, test_size=0.3, random_state=seed, stratify=y)


def generate_eval_plots(out_path: Path | None = None) -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if out_path is None:
        out_path = Path(__file__).resolve().parent.parent / "assets" / "roc_and_pr_curves.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    X_tr, X_te, y_tr, y_te = load_imbalanced_fraud_data()
    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_tr)
    X_te_s = scaler.transform(X_te)

    dummy = DummyClassifier(strategy="most_frequent").fit(X_tr_s, y_tr)
    clf = LogisticRegression(class_weight="balanced", max_iter=1000).fit(X_tr_s, y_tr)
    probs = clf.predict_proba(X_te_s)[:, 1]

    fpr, tpr, _ = roc_curve(y_te, probs)
    prec, rec, _ = precision_recall_curve(y_te, probs)
    roc_auc = roc_auc_score(y_te, probs)
    pr_auc = average_precision_score(y_te, probs)
    dummy_f1 = f1_score(y_te, dummy.predict(X_te_s))

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].plot(fpr, tpr, label=f"LogReg (AUC={roc_auc:.3f})")
    axes[0].plot([0, 1], [0, 1], "k--", label=f"Dummy (F1={dummy_f1:.2f})")
    axes[0].set_xlabel("False Positive Rate")
    axes[0].set_ylabel("True Positive Rate")
    axes[0].set_title("ROC Curve (95:5 Imbalance)")
    axes[0].legend()

    axes[1].plot(rec, prec, label=f"LogReg (AP={pr_auc:.3f})")
    axes[1].axhline(y_te.mean(), color="k", linestyle="--", label="Random Baseline")
    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].set_title("Precision-Recall Curve")
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(out_path, dpi=140)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    p = generate_eval_plots()
    print(f"Saved plot to {p}")
