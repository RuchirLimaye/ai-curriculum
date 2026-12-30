"""Demo: trains the from-scratch models, compares with scikit-learn, and saves figures to reports/.

python demo.py            (needs numpy, matplotlib; scikit-learn optional for the comparison)
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from mlscratch import attention as att
from mlscratch import data, metrics
from mlscratch.linear import LinearRegression, LogisticRegression
from mlscratch.mlp import MLP

OUT = Path("reports")


def boundary_plot(ax, predict, X, y, title: str) -> None:
    xx, yy = np.meshgrid(np.linspace(X[:, 0].min() - 0.3, X[:, 0].max() + 0.3, 250),
                         np.linspace(X[:, 1].min() - 0.3, X[:, 1].max() + 0.3, 250))
    zz = predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
    ax.contourf(xx, yy, zz, alpha=0.25, cmap="coolwarm", levels=[-0.5, 0.5, 1.5])
    ax.scatter(X[:, 0], X[:, 1], c=y, cmap="coolwarm", edgecolor="k", s=18)
    ax.set_title(title)


def regression_demo() -> None:
    X, y, w, b = data.make_regression(n=500, d=3, noise=0.5, seed=1)
    normal = LinearRegression().fit(X, y)
    gd = LinearRegression(solver="gd", lr=0.1, epochs=300).fit(X, y)
    print("== linear regression ==")
    print("true w:        ", np.round(w, 3), "b =", b)
    print("normal eq. w:  ", np.round(normal.coef_, 3), "b =", round(normal.intercept_, 3))
    print("grad. desc. w: ", np.round(gd.coef_, 3), "b =", round(gd.intercept_, 3))
    print("R^2 (train):   ", round(metrics.r2_score(y, normal.predict(X)), 4))
    try:
        from sklearn.linear_model import LinearRegression as Sk
        sk = Sk().fit(X, y)
        print("sklearn w:     ", np.round(sk.coef_, 3), "b =", round(float(sk.intercept_), 3))
    except ImportError:
        print("(scikit-learn not installed: skipping comparison)")
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot(gd.loss_history_)
    ax.set(title="Gradient descent: loss vs iteration", xlabel="iteration", ylabel="loss", yscale="log")
    fig.tight_layout(); fig.savefig(OUT / "01_gd_loss.png", dpi=130); plt.close(fig)


def classification_demo() -> None:
    print("\n== spirals: linear model vs neural network ==")
    X, y = data.make_spirals(n_per_class=200, noise=0.15, seed=1)
    Xtr, Xte, ytr, yte = data.train_test_split(X, y, seed=1)
    logit = LogisticRegression(lr=0.5, epochs=1500).fit(Xtr, ytr)
    net = MLP([2, 32, 32, 2], activation="tanh", seed=1).fit(Xtr, ytr, epochs=300, lr=0.01, batch_size=32)
    for name, pred in (("logistic regression", logit.predict(Xte)), ("MLP 2-32-32-2", net.predict(Xte))):
        p, r, f = metrics.precision_recall_f1(yte, pred)
        print(f"{name:<20} acc={metrics.accuracy(yte, pred):.3f} precision={p:.3f} recall={r:.3f} f1={f:.3f}")
    fig, axes = plt.subplots(1, 3, figsize=(13, 4))
    boundary_plot(axes[0], logit.predict, Xte, yte, "Logistic regression (linear boundary)")
    boundary_plot(axes[1], net.predict, Xte, yte, "MLP (non-linear boundary)")
    axes[2].plot(net.loss_history_)
    axes[2].set(title="MLP training loss", xlabel="epoch", ylabel="cross-entropy")
    fig.tight_layout(); fig.savefig(OUT / "02_spirals.png", dpi=130); plt.close(fig)


def attention_demo() -> None:
    print("\n== self-attention ==")
    tokens = ["the", "cat", "sat", "on", "the", "mat"]
    rng = np.random.default_rng(3)
    d_model = 16
    vocab = {t: rng.normal(size=d_model) for t in set(tokens)}
    x = np.stack([vocab[t] for t in tokens]) + att.sinusoidal_positional_encoding(len(tokens), d_model)
    mha = att.MultiHeadSelfAttention(d_model=d_model, n_heads=4, seed=0)
    _, w_full = mha.forward(x)
    _, w_causal = mha.forward(x, causal=True)
    print("row sums (should be 1):", np.round(w_causal[0].sum(axis=1), 3))
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, w, title in ((axes[0], w_full[0], "bidirectional (head 0)"), (axes[1], w_causal[0], "causal mask (head 0)")):
        im = ax.imshow(w, cmap="viridis", vmin=0, vmax=1)
        ax.set_xticks(range(len(tokens)), tokens, rotation=45)
        ax.set_yticks(range(len(tokens)), tokens)
        ax.set(title=title, xlabel="attends to (key)", ylabel="query token")
    fig.colorbar(im, ax=axes, shrink=0.8)
    fig.savefig(OUT / "03_attention.png", dpi=130); plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    regression_demo()
    classification_demo()
    attention_demo()
    print(f"\nfigures saved in {OUT}/")
