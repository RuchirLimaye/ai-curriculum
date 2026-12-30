"""Reference solutions for worksheet parts B and C. Run: python solutions_code.py (needs numpy, pandas)."""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

rng = np.random.default_rng(0)

# ---------------- Part B: NumPy ----------------
# B1: column standardisation with broadcasting
X = rng.normal(size=(6, 4))
Z = (X - X.mean(axis=0)) / X.std(axis=0)
assert np.allclose(Z.mean(axis=0), 0) and np.allclose(Z.std(axis=0), 1)

# B2: cosine similarity of q to all rows; top-3
def top_cosine(X: np.ndarray, q: np.ndarray, k: int = 3) -> np.ndarray:
    sims = (X @ q) / (np.linalg.norm(X, axis=1) * np.linalg.norm(q))
    return np.argsort(-sims)[:k]

M = rng.normal(size=(1000, 64))
q = M[17] + 0.01 * rng.normal(size=64)
assert top_cosine(M, q)[0] == 17

# B3: pairwise distance matrix via broadcasting: (n,1,d) - (1,n,d) -> (n,n,d)
def pairwise(X: np.ndarray) -> np.ndarray:
    diff = X[:, None, :] - X[None, :, :]
    return np.sqrt((diff ** 2).sum(axis=-1))

D = pairwise(M[:50])
assert np.allclose(D, D.T) and np.allclose(np.diag(D), 0)

# B4: loop vs vectorised
a = rng.random(10**6)
t0 = time.perf_counter(); s_loop = sum(x * x for x in a.tolist()); t_loop = time.perf_counter() - t0
t0 = time.perf_counter(); s_vec = np.sum(a * a); t_vec = time.perf_counter() - t0
assert np.isclose(s_loop, s_vec) and t_vec < t_loop

# B5: three ways to zero out negatives
v = np.array([-2.0, 3.0, -1.0, 4.0])
w1 = v.copy(); w1[w1 < 0] = 0
w2 = np.where(v < 0, 0, v)
w3 = np.clip(v, 0, None)
assert np.array_equal(w1, w2) and np.array_equal(w2, w3)

# B6: moving average (valid mode) via convolution and via cumsum
temps = rng.normal(20, 3, 30)
ma_conv = np.convolve(temps, np.ones(7) / 7, mode="valid")
cs = np.cumsum(np.insert(temps, 0, 0))
ma_cs = (cs[7:] - cs[:-7]) / 7
assert np.allclose(ma_conv, ma_cs) and len(ma_conv) == 24

# B7: checkerboard + view demonstration
cb = np.zeros((8, 8), dtype=int)
cb[::2, 1::2] = 1
cb[1::2, ::2] = 1
assert cb.sum() == 32
row = cb[0]            # basic slicing returns a view
row[0] = 9
assert cb[0, 0] == 9

# B8: one-hot without loops
y = np.array([0, 2, 1, 2])
onehot = np.eye(3, dtype=int)[y]
assert onehot.tolist() == [[1, 0, 0], [0, 0, 1], [0, 1, 0], [0, 0, 1]]

# B9: stable softmax (subtracting the max avoids overflow in exp without changing the result)
def softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=1, keepdims=True)
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)

logits = np.array([[1000.0, 1001.0, 1002.0], [0.0, 0.0, 0.0]])
p = softmax(logits)
assert np.allclose(p.sum(axis=1), 1) and np.isfinite(p).all()

# B10: top-k without full sort
big = rng.random(1_000_000)
k = 5
idx = np.argpartition(big, -k)[-k:]
idx = idx[np.argsort(-big[idx])]
assert np.allclose(big[idx], np.sort(big)[::-1][:k])

# ---------------- Part C: pandas ----------------
sales = pd.DataFrame({
    "order_id": [1, 2, 3, 4, 5, 6, 7, 8, 8],
    "date": ["2025-01-03", "2025-01-15", "2025-02-02", "2025-02-20", "2025-03-05", "2025-03-07", "2025-03-30", "2025-04-01", "2025-04-01"],
    "customer": ["ann", "bob", "ann", "cy", "bob", "ann", "dee", None, None],
    "region": ["N", "S", "N", "E", " s", "N", "E", "S", "S"],
    "units": [2, 1, 5, np.nan, 3, 1, 4, 2, 2],
    "price": [10.0, 25.0, 10.0, 40.0, 25.0, 10.0, 400.0, 25.0, 25.0],
})
customers = pd.DataFrame({"customer": ["ann", "bob", "cy", "eve"], "tier": ["gold", "silver", "silver", "gold"]})

# C1 inspect
assert sales.shape == (9, 6)
assert sales.isna().sum()["units"] == 1 and sales.duplicated().sum() == 1

# C2 clean
clean = (
    sales.drop_duplicates()
         .assign(date=lambda d: pd.to_datetime(d["date"]), region=lambda d: d["region"].str.strip().str.upper())
         .dropna(subset=["units"])
         .astype({"units": int})
         .reset_index(drop=True)
)
assert len(clean) == 7 and set(clean["region"]) == {"N", "S", "E"}

# C3 outlier price (order 7: 400 vs typical 10-40). IQR rule flags it; here we cap to the 75th percentile + 1.5 IQR
q1, q3 = clean["price"].quantile([0.25, 0.75])
upper = q3 + 1.5 * (q3 - q1)
outlier = clean["price"] > upper
assert outlier.sum() == 1 and clean.loc[outlier, "order_id"].iloc[0] == 7
clean = clean.assign(price=clean["price"].clip(upper=upper))   # alternative: investigate with the data owner first

# C4 revenue and month
clean = clean.assign(revenue=lambda d: d["units"] * d["price"], month=lambda d: d["date"].dt.to_period("M"))

# C5 totals
by_month = clean.groupby("month")["revenue"].sum()
by_region = clean.groupby("region")["revenue"].sum().sort_values(ascending=False)
assert by_month.index.is_monotonic_increasing and by_region.iloc[0] >= by_region.iloc[-1]

# C6 share per region (%)
share = (by_region / by_region.sum() * 100).round(1)
assert abs(share.sum() - 100) < 0.2

# C7 left join; many_to_one validate ensures each sales row matches at most one customer row
joined = clean.merge(customers, on="customer", how="left", validate="many_to_one")
assert len(joined) == len(clean)
no_tier = joined["tier"].isna().sum()      # 'dee' is not in customers; order 8 has no customer at all
assert no_tier == 2

# C8 pivot with totals
pt = clean.pivot_table(index="month", columns="region", values="revenue", aggfunc="sum", fill_value=0, margins=True)
assert pt.loc["All", "All"] == clean["revenue"].sum()

# C9 per-customer summary
cust = clean.groupby("customer").agg(
    orders=("order_id", "count"), revenue=("revenue", "sum"), first=("date", "min"), last=("date", "max")
)
assert cust.loc["ann", "orders"] == 3

# C10 rank within tier
tiered = cust.reset_index().merge(customers, on="customer", how="left")
tiered["rank_in_tier"] = tiered.groupby("tier")["revenue"].rank(ascending=False, method="min")
assert tiered["rank_in_tier"].min() == 1

# C11 3-month rolling sum (first two values are NaN because there is not enough history)
roll = by_month.rolling(3).sum()
assert roll.iloc[:2].isna().all()

# C12 big_order flag
thr = clean["revenue"].quantile(0.75)
clean = clean.assign(big_order=clean["revenue"] > thr)
ct = pd.crosstab(clean["region"], clean["big_order"])
assert ct.to_numpy().sum() == len(clean)

print("worksheet reference solutions: all asserts passed")
