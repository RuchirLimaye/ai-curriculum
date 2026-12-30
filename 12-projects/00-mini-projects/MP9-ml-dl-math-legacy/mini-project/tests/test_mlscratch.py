from __future__ import annotations

import numpy as np
import pytest

from mlscratch import attention as att
from mlscratch import data, metrics
from mlscratch.linear import LinearRegression, LogisticRegression, sigmoid
from mlscratch.mlp import MLP, numerical_gradients, relative_error, softmax

sklearn = pytest.importorskip("sklearn", reason="scikit-learn used only for cross-checks")


# ---------- data / preprocessing ----------
def test_standardizer_uses_train_statistics_only():
    X_train = np.array([[1.0, 10.0], [3.0, 30.0]])
    X_test = np.array([[2.0, 20.0]])
    sc = data.Standardizer().fit(X_train)
    assert np.allclose(sc.transform(X_train).mean(axis=0), 0)
    assert np.allclose(sc.transform(X_test), [[0.0, 0.0]])


def test_split_is_disjoint_and_reproducible():
    X, y = np.arange(100).reshape(100, 1), np.arange(100)
    a = data.train_test_split(X, y, 0.2, seed=1)
    b = data.train_test_split(X, y, 0.2, seed=1)
    assert np.array_equal(a[1], b[1]) and len(a[1]) == 20 and not set(a[3]) & set(a[2])


# ---------- metrics vs scikit-learn ----------
def test_metrics_match_sklearn():
    from sklearn import metrics as sk

    rng = np.random.default_rng(0)
    y = rng.integers(0, 2, 300)
    s = np.round(rng.random(300) * 0.6 + 0.4 * y, 2)            # rounded -> many ties
    pred = (s > 0.5).astype(int)
    assert metrics.accuracy(y, pred) == pytest.approx(sk.accuracy_score(y, pred))
    p, r, f = metrics.precision_recall_f1(y, pred)
    assert (p, r, f) == pytest.approx((sk.precision_score(y, pred), sk.recall_score(y, pred), sk.f1_score(y, pred)))
    assert metrics.roc_auc(y, s) == pytest.approx(sk.roc_auc_score(y, s))
    assert np.array_equal(metrics.confusion_matrix(y, pred), sk.confusion_matrix(y, pred))
    yr = rng.normal(size=50)
    assert metrics.r2_score(yr, yr * 0.9) == pytest.approx(sk.r2_score(yr, yr * 0.9))
    assert metrics.mse(yr, yr * 0.9) == pytest.approx(sk.mean_squared_error(yr, yr * 0.9))


def test_auc_requires_both_classes():
    with pytest.raises(ValueError):
        metrics.roc_auc(np.zeros(5, dtype=int), np.arange(5))


# ---------- linear regression ----------
def test_linear_normal_equation_recovers_true_parameters():
    X, y, w, b = data.make_regression(n=2000, d=4, noise=0.1, seed=1)
    m = LinearRegression().fit(X, y)
    assert np.allclose(m.coef_, w, atol=0.05) and m.intercept_ == pytest.approx(b, abs=0.05)


def test_linear_matches_sklearn_and_gd_converges():
    from sklearn.linear_model import LinearRegression as SkLR

    X, y, _, _ = data.make_regression(n=300, d=3, noise=0.5, seed=2)
    ours = LinearRegression().fit(X, y)
    sk = SkLR().fit(X, y)
    assert np.allclose(ours.coef_, sk.coef_) and ours.intercept_ == pytest.approx(sk.intercept_)
    gd = LinearRegression(solver="gd", lr=0.1, epochs=3000).fit(X, y)
    assert np.allclose(gd.coef_, ours.coef_, atol=1e-3)
    assert gd.loss_history_[-1] < gd.loss_history_[0]


def test_ridge_equivalence_and_shrinkage():
    from sklearn.linear_model import Ridge

    X, y, _, _ = data.make_regression(n=200, d=3, noise=0.5, seed=3)
    l2 = 0.5
    ours = LinearRegression(l2=l2).fit(X, y)
    sk = Ridge(alpha=len(X) * l2).fit(X, y)
    assert np.allclose(ours.coef_, sk.coef_, atol=1e-6)
    assert np.linalg.norm(ours.coef_) < np.linalg.norm(LinearRegression().fit(X, y).coef_)


def test_invalid_solver():
    with pytest.raises(ValueError):
        LinearRegression(solver="magic")


# ---------- logistic regression ----------
def test_sigmoid_is_stable_and_symmetric():
    z = np.array([-1000.0, -2.0, 0.0, 2.0, 1000.0])
    s = sigmoid(z)
    assert np.all((s >= 0) & (s <= 1)) and np.isfinite(s).all()
    assert np.allclose(s + sigmoid(-z), 1.0)


def test_logistic_learns_blobs_and_is_calibrated_in_range():
    X, y = data.make_blobs(n=600, separation=4.0, seed=4)
    Xtr, Xte, ytr, yte = data.train_test_split(X, y, seed=4)
    sc = data.Standardizer().fit(Xtr)
    model = LogisticRegression(lr=0.5, epochs=2000).fit(sc.transform(Xtr), ytr)
    p = model.predict_proba(sc.transform(Xte))
    assert ((p >= 0) & (p <= 1)).all()
    assert metrics.accuracy(yte, model.predict(sc.transform(Xte))) > 0.95
    assert metrics.roc_auc(yte, p) > 0.98
    assert model.loss_history_[-1] < model.loss_history_[0]


def test_logistic_close_to_sklearn_with_matching_regularisation():
    from sklearn.linear_model import LogisticRegression as SkLogit

    X, y = data.make_blobs(n=400, separation=2.0, seed=5)
    n, l2 = len(X), 0.1
    ours = LogisticRegression(l2=l2, lr=0.5, epochs=5000, tol=1e-12).fit(X, y)
    sk = SkLogit(C=1.0 / (n * l2), tol=1e-10, max_iter=1000).fit(X, y)        # C = 1 / (n * l2)
    assert np.allclose(ours.coef_, sk.coef_[0], atol=1e-2)
    assert ours.intercept_ == pytest.approx(sk.intercept_[0], abs=1e-2)


# ---------- neural network ----------
def test_softmax_rows_sum_to_one_and_handle_large_logits():
    p = softmax(np.array([[1000.0, 1001.0, 1002.0], [0.0, 0.0, 0.0]]))
    assert np.allclose(p.sum(axis=1), 1) and np.isfinite(p).all()


@pytest.mark.parametrize("activation", ["relu", "tanh"])
def test_backprop_matches_numerical_gradients(activation):
    rng = np.random.default_rng(0)
    X = rng.normal(size=(8, 3))
    y = rng.integers(0, 3, 8)
    net = MLP([3, 5, 4, 3], activation=activation, l2=0.01, seed=1)
    _, dWs, dbs = net.loss_and_grads(X, y)
    num_W, num_b = numerical_gradients(net, X, y)
    for a, b in zip(dWs + dbs, num_W + num_b, strict=True):
        assert relative_error(a, b) < 1e-5


def test_mlp_solves_xor_that_linear_models_cannot():
    X, y = data.make_xor(n=600, seed=0)
    Xtr, Xte, ytr, yte = data.train_test_split(X, y, seed=0)
    linear = LogisticRegression(lr=0.5, epochs=1000).fit(Xtr, ytr)
    assert metrics.accuracy(yte, linear.predict(Xte)) < 0.7                  # ~chance: XOR is not linearly separable
    net = MLP([2, 16, 16, 2], activation="relu", seed=0).fit(Xtr, ytr, epochs=150, lr=0.01, batch_size=32)
    assert metrics.accuracy(yte, net.predict(Xte)) > 0.93
    assert net.loss_history_[-1] < net.loss_history_[0]


def test_mlp_fits_spirals():
    X, y = data.make_spirals(n_per_class=200, noise=0.15, seed=1)
    Xtr, Xte, ytr, yte = data.train_test_split(X, y, seed=1)
    net = MLP([2, 32, 32, 2], activation="tanh", seed=1).fit(Xtr, ytr, epochs=300, lr=0.01, batch_size=32)
    assert metrics.accuracy(yte, net.predict(Xte)) > 0.9


def test_mlp_rejects_bad_options():
    with pytest.raises(ValueError):
        MLP([2, 3], activation="sigmoidish")
    with pytest.raises(ValueError):
        MLP([2, 3, 2]).fit(np.zeros((4, 2)), np.zeros(4, dtype=int), epochs=1, optimizer="rmsprop")


# ---------- attention ----------
def test_attention_weights_are_a_distribution_and_shapes_match():
    rng = np.random.default_rng(0)
    Q, K, V = rng.normal(size=(5, 8)), rng.normal(size=(7, 8)), rng.normal(size=(7, 4))
    out, w = att.scaled_dot_product_attention(Q, K, V)
    assert out.shape == (5, 4) and w.shape == (5, 7)
    assert np.allclose(w.sum(axis=-1), 1) and (w >= 0).all()


def test_causal_mask_blocks_the_future():
    rng = np.random.default_rng(1)
    x = rng.normal(size=(6, 6))
    _, w = att.scaled_dot_product_attention(x, x, x, att.causal_mask(6))
    assert np.allclose(np.triu(w, k=1), 0, atol=1e-12)
    assert np.allclose(w.sum(axis=-1), 1)
    assert w[0, 0] == pytest.approx(1.0)


def test_attention_is_permutation_equivariant_without_positions():
    mha = att.MultiHeadSelfAttention(d_model=16, n_heads=4, seed=0)
    rng = np.random.default_rng(2)
    x = rng.normal(size=(6, 16))
    perm = rng.permutation(6)
    out, _ = mha.forward(x)
    out_perm, _ = mha.forward(x[perm])
    assert np.allclose(out[perm], out_perm)                       # order is invisible to attention alone
    pe = att.sinusoidal_positional_encoding(6, 16)
    a, _ = mha.forward(x + pe)
    b, _ = mha.forward(x[perm] + pe)
    assert not np.allclose(a[perm], b)                            # positional encodings make order matter


def test_multihead_shapes_and_validation():
    mha = att.MultiHeadSelfAttention(d_model=12, n_heads=3, seed=0)
    out, w = mha.forward(np.ones((5, 12)), causal=True)
    assert out.shape == (5, 12) and w.shape == (3, 5, 5)
    with pytest.raises(ValueError):
        att.MultiHeadSelfAttention(d_model=10, n_heads=3)


def test_positional_encoding_properties():
    pe = att.sinusoidal_positional_encoding(50, 16)
    assert pe.shape == (50, 16) and np.abs(pe).max() <= 1
    assert np.allclose(pe[0, 0::2], 0) and np.allclose(pe[0, 1::2], 1)       # sin(0)=0, cos(0)=1
