"""Reference solutions for worksheet 09 (numeric parts and selected coding tasks).
Run: python solutions_code.py   (needs numpy, scikit-learn)
"""
from __future__ import annotations

import time

import numpy as np

rng = np.random.default_rng(0)

# ---------------- Part B ----------------
# B1 cosine similarity
a, b = np.array([1, 2, 3.0]), np.array([2, 0, 1.0])
cos = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
assert round(cos, 4) == 0.5976

# B2 logistic regression single example
x, w, bias, y = np.array([1.0, 2.0]), np.array([0.5, -0.25]), 0.1, 1
z = w @ x + bias
p = 1 / (1 + np.exp(-z))
loss = -np.log(p)
dw, db = (p - y) * x, p - y
assert abs(z - 0.1) < 1e-12 and round(p, 4) == 0.525 and round(loss, 4) == 0.6444
assert np.allclose(dw, [-0.475, -0.9500], atol=1e-3) and round(db, 3) == -0.475

# B3 softmax and temperature
def softmax(v, T=1.0):
    e = np.exp((v - v.max()) / T)
    return e / e.sum()

logits = np.array([2.0, 1.0, 0.0])
p1, p05 = softmax(logits), softmax(logits, 0.5)
assert np.allclose(p1, [0.6652, 0.2447, 0.0900], atol=1e-4)
assert np.allclose(p05, [0.8668, 0.1173, 0.0159], atol=1e-4)
assert round(-np.log(p1[0]), 4) == 0.4076

# B4 Bayes (specificity 95% -> false positive rate 5%)
prev, sens, spec = 0.01, 0.99, 0.95
posterior = sens * prev / (sens * prev + (1 - spec) * (1 - prev))
assert round(posterior, 4) == 0.1667            # only ~17% of positives are truly ill: base-rate effect

# B5 confusion matrix metrics
TP, FP, FN, TN = 40, 10, 20, 930
acc = (TP + TN) / (TP + FP + FN + TN)
prec, rec = TP / (TP + FP), TP / (TP + FN)
f1 = 2 * prec * rec / (prec + rec)
assert (acc, prec) == (0.97, 0.8) and round(rec, 4) == 0.6667 and round(f1, 4) == 0.7273

# B6 memory
assert 13e9 * 2 / 1e9 == 26.0                    # (a) 26 GB for weights in fp16
assert 13e9 * 16 / 1e9 == 208.0                  # (b) ~208 GB for training state (before activations)
assert 1_000_000 * 768 * 4 / 1e9 == 3.072        # (c) 3.07 GB

# B7 MLP parameters
sizes = [784, 128, 64, 10]
params = sum(i * o + o for i, o in zip(sizes[:-1], sizes[1:]))
assert params == 109_386

# B8 convolution arithmetic
n_in, k, s, pad = 224, 7, 2, 3
assert (n_in + 2 * pad - k) // s + 1 == 112
assert 7 * 7 * 3 * 64 + 64 == 9472

# B9 transformer parameter estimate
L, d, V = 12, 768, 50257
blocks, emb = 12 * L * d * d, V * d
assert blocks == 84_934_656 and abs((blocks + emb) / 1e6 - 123.5) < 0.1       # GPT-2 small is about 124M

# B10 gradient descent on x^2 - 4x + 5
xg = 0.0
xs = []
for _ in range(2):
    xg = xg - 0.1 * (2 * xg - 4)
    xs.append(xg)
assert np.allclose(xs, [0.4, 0.72])               # minimum at x = 2 where f = 1

# B11 perplexity
assert round(np.exp(2.3), 2) == 9.97

# B12 entropy in bits
pr = np.array([0.5, 0.25, 0.25])
assert -(pr * np.log2(pr)).sum() == 1.5

# B13 attention by hand
Q, K, V_ = np.array([[1.0, 0.0]]), np.eye(2), np.array([[1.0, 2.0], [3.0, 4.0]])
scores = Q @ K.T / np.sqrt(2)
wts = np.exp(scores) / np.exp(scores).sum()
out = wts @ V_
assert np.allclose(wts, [[0.6698, 0.3302]], atol=1e-4) and np.allclose(out, [[1.6605, 2.6605]], atol=1e-4)

# B14 KV cache bytes
kv = 2 * 32 * 8 * 128 * 4096 * 1 * 2
assert kv == 536_870_912                          # 0.5 GiB for a single 4k-token sequence

# B15 backprop by hand: yhat = w2 * relu(w1 * x)
x_, w1, w2, t = 2.0, 0.5, -1.0, 1.0
z1 = w1 * x_
h = max(0.0, z1)
yhat = w2 * h
dL_dyhat = yhat - t                               # (-1 - 1) = -2
dL_dw2 = dL_dyhat * h                             # -2 * 1 = -2
dL_dw1 = dL_dyhat * w2 * (1.0 if z1 > 0 else 0.0) * x_      # -2 * -1 * 1 * 2 = 4
assert (dL_dw2, dL_dw1) == (-2.0, 4.0)

# ---------------- Part C (selected) ----------------
# C1 k-NN
class KNN:
    def fit(self, X, y):
        self.X, self.y = X, y
        return self

    def predict(self, X, k=5):
        d = ((X[:, None, :] - self.X[None, :, :]) ** 2).sum(-1)
        nn = np.argsort(d, axis=1)[:, :k]
        votes = self.y[nn]
        return np.array([np.bincount(v).argmax() for v in votes])

from sklearn.datasets import make_blobs
from sklearn.neighbors import KNeighborsClassifier

Xb, yb = make_blobs(n_samples=300, centers=3, cluster_std=2.0, random_state=0)
ours = KNN().fit(Xb[:200], yb[:200]).predict(Xb[200:], k=5)
theirs = KNeighborsClassifier(5).fit(Xb[:200], yb[:200]).predict(Xb[200:])
assert (ours == theirs).mean() > 0.97

# C2 PCA via SVD
def pca(X, k):
    Xc = X - X.mean(axis=0)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    explained = (S**2) / (S**2).sum()
    return Xc @ Vt[:k].T, explained[:k]

from sklearn.decomposition import PCA

Xp = rng.normal(size=(200, 5)) @ rng.normal(size=(5, 5))
Z, ev = pca(Xp, 2)
sk = PCA(2).fit(Xp)
assert np.allclose(ev, sk.explained_variance_ratio_)
assert np.allclose(np.abs(Z), np.abs(sk.transform(Xp)))                    # equal up to sign

# C3 k-means (Lloyd)
def kmeans(X, k, iters=100, seed=0):
    r = np.random.default_rng(seed)
    C = X[r.choice(len(X), k, replace=False)]
    for _ in range(iters):
        lab = ((X[:, None] - C[None]) ** 2).sum(-1).argmin(1)
        newC = np.array([X[lab == j].mean(0) if (lab == j).any() else C[j] for j in range(k)])
        if np.allclose(newC, C):
            break
        C = newC
    return C, lab, ((X - C[lab]) ** 2).sum()

from sklearn.cluster import KMeans

best = min(kmeans(Xb, 3, seed=s)[2] for s in range(5))
assert best <= KMeans(3, n_init=10, random_state=0).fit(Xb).inertia_ * 1.05

# C4 threshold for >= 90% recall with max precision
def threshold_for_recall(y, s, target=0.9):
    best = None
    for t in np.unique(s):
        pred = s >= t
        tp = (pred & (y == 1)).sum(); fp = (pred & (y == 0)).sum(); fn = ((~pred) & (y == 1)).sum()
        rec = tp / (tp + fn); prec = tp / (tp + fp) if tp + fp else 0
        if rec >= target and (best is None or prec > best[1]):
            best = (t, prec, rec)
    return best

ys = rng.integers(0, 2, 1000)
ss = ys * 0.8 + rng.normal(0, 0.5, 1000)
t, prec_t, rec_t = threshold_for_recall(ys, ss)
assert rec_t >= 0.9 and 0.5 < prec_t < 1

# C5 optimisers on f(x, y) = x^2 + 10 y^2
def grad(p):
    return np.array([2 * p[0], 20 * p[1]])

def f(p):
    return p[0] ** 2 + 10 * p[1] ** 2

def run(opt, steps=50, lr=0.01):
    p = np.array([5.0, 5.0]); m = np.zeros(2); v = np.zeros(2)
    for t_ in range(1, steps + 1):
        g = grad(p)
        if opt == "sgd":
            p = p - lr * g
        elif opt == "momentum":
            m = 0.9 * m + g
            p = p - lr * m
        else:                                   # adam (lr 0.3: each coordinate moves ~lr per step regardless of curvature)
            m = 0.9 * m + 0.1 * g
            v = 0.999 * v + 0.001 * g * g
            p = p - 0.3 * (m / (1 - 0.9**t_)) / (np.sqrt(v / (1 - 0.999**t_)) + 1e-8)
    return f(p)

res = {o: run(o) for o in ("sgd", "momentum", "adam")}
assert res["adam"] < res["momentum"] < res["sgd"]       # same 50-step budget: momentum and Adam beat plain SGD

# C9 softmax+CE gradient = p - onehot
z = rng.normal(size=5); target = 2
def ce(z):
    pz = np.exp(z - z.max()); pz /= pz.sum()
    return -np.log(pz[target])
num = np.array([(ce(z + e) - ce(z - e)) / 2e-6 for e in np.eye(5) * 1e-6])
pz = np.exp(z - z.max()); pz /= pz.sum(); pz[target] -= 1
assert np.allclose(num, pz, atol=1e-6)

# C10 causal attention: changing a future token leaves earlier outputs unchanged
from importlib import import_module
import sys
sys.path.insert(0, "mini-project")
att = import_module("mlscratch.attention")
X = rng.normal(size=(6, 8))
o1, _ = att.scaled_dot_product_attention(X, X, X, att.causal_mask(6))
X2 = X.copy(); X2[5] += 10
o2, _ = att.scaled_dot_product_attention(X2, X2, X2, att.causal_mask(6))
assert np.allclose(o1[:5], o2[:5]) and not np.allclose(o1[5], o2[5])

# C12 embedding search
N, D = 10_000, 128
E = rng.normal(size=(N, D)); E /= np.linalg.norm(E, axis=1, keepdims=True)
q = E[1234] + 0.02 * rng.normal(size=D); q /= np.linalg.norm(q)
sims = E @ q
top_full = np.argsort(-sims)[:5]
part = np.argpartition(-sims, 5)[:5]; top_part = part[np.argsort(-sims[part])]
assert top_full[0] == 1234 and np.array_equal(top_full, top_part)

# C13 ECE
from sklearn.linear_model import LogisticRegression as SkLR
Xc, yc = make_blobs(n_samples=2000, centers=2, cluster_std=3.0, random_state=1)
pc = SkLR().fit(Xc[:1000], yc[:1000]).predict_proba(Xc[1000:])[:, 1]
yt = yc[1000:]
bins = np.linspace(0, 1, 11)
ece = 0.0
for lo, hi in zip(bins[:-1], bins[1:]):
    m = (pc >= lo) & (pc < hi if hi < 1 else pc <= hi)
    if m.any():
        ece += m.mean() * abs(yt[m].mean() - pc[m].mean())
assert 0 <= ece < 0.1

print("worksheet 09 reference solutions: all asserts passed")
