# 05: Playful Lesson Template & Worked Sample

> *"If you can't explain it to a 12-year-old, you don't understand the intuition. If you can't derive it on a whiteboard, you don't understand the guarantees. A great AI lesson gives you both."*

This document defines the **Quest Lesson Format** proposed in [02-suggestions.md](02-suggestions.md) and shows a **full worked sample** rewritten from the current 38-line [03-classical-ml/02-regression/notes.md](../03-classical-ml/02-regression/notes.md).

---

## Part 1: The Quest Lesson Blueprint

### 1.1 Module folder layout (replacing the 11 hollow files)

```text
03-classical-ml/02-regression/
├── lesson.md          ← The 10-section Quest lesson (story → toy → hand → code → math → recall)
├── lab.ipynb          ← Interactive notebook (sliders, plots, "Predict → Run → Explain" cells)
├── src/
│   ├── scratch.py     ← Track A: pure Python / NumPy from scratch (≤ 60 lines per algorithm)
│   └── real_tool.py   ← Track B: scikit-learn / PyTorch on Dataset Universe data
├── tests/
│   └── test_lesson.py ← Finite-difference gradient check + Track A ≈ Track B agreement test
├── boss-fight/
│   ├── README.md      ← PACE-structured project spec + rubric
│   ├── starter.py     ← NotImplementedError skeleton
│   └── test_boss.py   ← Automated grading tests
├── assets/            ← Conceptual diagrams + generated plots (min 2 per lesson)
└── cards.csv          ← 10 Anki-ready Q/A recall cards
```

### 1.2 The 10-section Quest skeleton

| # | Section | What goes here | Rule |
|---:|---|---|---|
| 1 | 🎯 **The Hook** | A mystery, game, or real-world puzzle | Never start with a definition |
| 2 | 🧸 **Toy World** | Analogy + conceptual diagram | A 12-year-old must get the core idea |
| 3 | ✋ **Unplugged** | 1 worked example with pen, paper, and tiny numbers | Feel the update step by hand |
| 4 | 🔨 **Build From Scratch (Track A)** | ≤ 60 lines of clean Python/NumPy + finite-diff check | No magic black boxes |
| 5 | 🏭 **Real Tool on Real Data (Track B)** | `sklearn` / `torch` on Dataset Universe + plot + `assert np.allclose` | Prove scratch matches library |
| 6 | 💥 **Break It!** | 3 deliberate failure experiments (*Predict → Run → Explain*) | Intuition comes from watching it fail |
| 7 | 📐 **The Math** | Full derivation, assumptions, geometry, Big-O complexity | MIT-level rigor |
| 8 | 🗣️ **Explain It Back** | 5-sentence kid explanation + interview follow-up drills | Feynman check |
| 9 | 🏆 **Boss Fight** | PACE-structured mini-project + grading rubric | Apply under ambiguity |
| 10 | 🔁 **Recall Cards** | 10 Q/A pairs (exported to `cards.csv`) | Spaced repetition (+1, +3, +7, +21 d) |

---

## Part 2: Worked Sample — `03-classical-ml/02-regression`

*(Before: 38 lines of compressed equations, 10 lines of 1-feature GD, 3-line lab, no real data, no plots. Below: the upgraded Quest lesson.)*

---

# Quest 02: The Taxi Tip Oracle 🚕

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~6 hours across 1 week · **Arcade:** A2  
> **Prerequisites:** `02-mathematics-for-ai/01-linear-algebra`, `06-optimization`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` §1, §4, §5); 📚 Read alongside: *AI for Everyone* W2 ("Workflow of an ML project").

---

## 1. 🎯 The Hook: Can you guess the tip before the meter stops?

You're sitting in a NYC Yellow Cab. The ride was **4.2 miles**, took **18 minutes**, started in **Midtown at 11:30 PM**, and the fare is **\$17.50**.

Before the passenger taps the screen, can you predict how much they'll tip?

Your friend says: *"Easy—just take 20% of the fare!"*  
You check 22,699 real NYC Yellow Taxi trips (`2017_Yellow_Taxi_Trip_Data.csv`) and find:
- Cash rides almost always record **\$0.00** tip (cash tips aren't logged on the meter!).
- Airport flat-rate rides have completely different tip habits than short hop rides.
- Some rows have **negative fares** or **0.0 miles**.

Simple rules break fast. Today you're going to build a **Taxi Tip Oracle** from scratch, verify it against `scikit-learn` on real NYC trips, **catch it cheating** with a sneaky data-leakage bug, and derive the exact math that keeps it from blowing up.

---

## 2. 🧸 Toy World: Fitting a Rubber Band to Pins on a Board

Imagine hammering nails into a wooden board:
- Each nail's **horizontal position** ($x$) is the trip distance.
- Each nail's **height** ($y$) is the tip paid.

Now stretch a **stiff straight wire** across the board and attach a **vertical rubber band** from every nail to the wire.

```
  Tip ($)
    ▲
  6 │           * (nail)
    │           │  ← rubber band pulls wire UP
  4 │       *───┼─── wire (prediction ŷ = wx + b)
    │       │
  2 │   *───┘
    │   │
  0 └───┴───────┴──────► Distance (miles)
        2       4
```

- The wire settles where the **total pull of all rubber bands** is smallest.
- Each rubber band pulls with energy proportional to $(\text{error})^2 = (y - \hat{y})^2$. That's **Mean Squared Error (MSE)**—squaring means big mistakes pull *much* harder than small ones, and the wire can't cancel a $+\$5$ miss with a $-\$5$ miss.

### What about Ridge ($L_2$) and Lasso ($L_1$)?

Suppose you also give the wire **100 extra knobs** (weather, day of week, random noise columns). If the wire is allowed to twist wildly to hit every single nail, it memorizes the board and fails on tomorrow's rides (**overfitting**).

So we attach **an extra anchor** pulling every weight $w_j$ back toward $0$:

| Method | The extra anchor | What it does to weights | Kid analogy |
|---|---|---|---|
| **OLS** | None | Lets weights grow as big as needed | Free-range wire |
| **Ridge ($L_2$)** | $\lambda \sum w_j^2$ | Shrinks all weights smoothly toward 0 (never exact 0) | **Bungee cord** to 0: harder pull the further you go |
| **Lasso ($L_1$)** | $\lambda \sum \|w_j\|$ | Snaps weak weights to **exact 0** | **Tax per knob**: if a knob isn't worth the tax, turn it completely off |

---

## 3. ✋ Unplugged: Do 1 Step of Gradient Descent With a Pencil

No computer yet. We have **3 tiny rides**:

| Ride $i$ | Distance $x_i$ (miles) | Actual Tip $y_i$ (\$) |
|---:|---:|---:|
| 1 | 1 | 2 |
| 2 | 2 | 4 |
| 3 | 3 | 6 |

*(Secret truth: $y = 2x + 0$. Let's see if our pencil discovers $w = 2, b = 0$!)*

Start with a bad guess: **$w = 0, b = 0$**, learning rate **$\eta = 0.1$**.

1. **Predict:** $\hat{y}_i = 0 \cdot x_i + 0 \implies [0, 0, 0]$.
2. **Errors ($e_i = \hat{y}_i - y_i$):** $[-2, -4, -6]$.
3. **MSE loss:** $\frac{1}{3}(4 + 16 + 36) = \frac{56}{3} \approx 18.67$.
4. **Gradients:**
   $$\frac{\partial L}{\partial w} = \frac{2}{3}\sum_{i=1}^3 e_i x_i = \frac{2}{3}\big((-2)(1) + (-4)(2) + (-6)(3)\big) = \frac{2}{3}(-28) = -18.67$$
   $$\frac{\partial L}{\partial b} = \frac{2}{3}\sum_{i=1}^3 e_i = \frac{2}{3}(-2 - 4 - 6) = -8.0$$
5. **Update:**
   $$w_{\text{new}} = 0 - 0.1(-18.67) = \mathbf{1.867}, \qquad b_{\text{new}} = 0 - 0.1(-8.0) = \mathbf{0.80}$$

**Check:** In *one* pencil step, $w$ jumped from $0$ to $1.867$ (right next to $2.0$!). Why did $b$ overshoot to $0.80$? Because $x$ wasn't centered—a clue for why **feature scaling** matters in Section 6!

---

## 4. 🔨 Build It From Scratch (Track A)

Write a multivariate Ridge regressor in `src/scratch.py` (under 45 lines) and verify your analytical gradient against finite differences.

```python
# src/scratch.py
import numpy as np


def ridge_loss_and_grad(X: np.ndarray, y: np.ndarray, w: np.ndarray, b: float, lam: float):
    """Return (loss, grad_w, grad_b) for Ridge regression (bias b is not regularized)."""
    n = len(y)
    err = (X @ w + b) - y
    loss = float(np.mean(err ** 2) + lam * np.sum(w ** 2))
    grad_w = (2.0 / n) * (X.T @ err) + 2.0 * lam * w
    grad_b = float((2.0 / n) * np.sum(err))
    return loss, grad_w, grad_b


def fit_ridge_gd(X: np.ndarray, y: np.ndarray, lam: float = 0.1, lr: float = 0.05, steps: int = 2000):
    w = np.zeros(X.shape[1], dtype=float)
    b = 0.0
    history = []
    for _ in range(steps):
        loss, gw, gb = ridge_loss_and_grad(X, y, w, b, lam)
        w -= lr * gw
        b -= lr * gb
        history.append(loss)
    return w, b, history


def fit_ridge_closed_form(X: np.ndarray, y: np.ndarray, lam: float = 0.1):
    """Closed form with an unpenalized intercept column."""
    n, d = X.shape
    X_aug = np.column_stack([X, np.ones(n)])
    reg = np.eye(d + 1)
    reg[-1, -1] = 0.0  # never penalize the bias!
    theta = np.linalg.solve(X_aug.T @ X_aug + n * lam * reg, X_aug.T @ y)
    return theta[:-1], float(theta[-1])
```

**Mandatory gradient check** (in `tests/test_lesson.py`):
```python
def test_gradient_matches_finite_difference():
    rng = np.random.default_rng(42)
    X = rng.normal(size=(30, 4))
    y = rng.normal(size=30)
    w = rng.normal(size=4)
    b, lam, eps = 0.3, 0.25, 1e-6

    _, gw, gb = ridge_loss_and_grad(X, y, w, b, lam)
    for j in range(len(w)):
        e = np.zeros_like(w); e[j] = eps
        lp, *_ = ridge_loss_and_grad(X, y, w + e, b, lam)
        lm, *_ = ridge_loss_and_grad(X, y, w - e, b, lam)
        assert np.isclose(gw[j], (lp - lm) / (2 * eps), atol=1e-5)
```

---

## 5. 🏭 Real Tool on Real Data (Track B): 22,699 NYC Taxi Trips

Now load `_sources/datasets/2017_Yellow_Taxi_Trip_Data.csv`, filter to credit-card trips (`payment_type == 1`, positive `fare_amount` and `trip_distance`), split train/test **before** scaling, and compare your `fit_ridge_closed_form` against `sklearn.linear_model.Ridge`.

```python
# src/real_tool.py
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


def load_taxi_features(csv_path: str):
    df = pd.read_csv(csv_path)
    df = df[(df["payment_type"] == 1) & (df["fare_amount"] > 0) & (df["trip_distance"] > 0)].copy()
    X = df[["trip_distance", "fare_amount", "passenger_count"]].to_numpy(dtype=float)
    y = df["tip_amount"].to_numpy(dtype=float)
    return train_test_split(X, y, test_size=0.2, random_state=42)
```

**Agreement test** (note `sklearn`'s `alpha = n * lam` because `sklearn` sums squared error instead of averaging by $n$!):
```python
def test_scratch_matches_sklearn():
    X_tr, X_te, y_tr, y_te = load_taxi_features("_sources/datasets/2017_Yellow_Taxi_Trip_Data.csv")
    scaler = StandardScaler()
    X_tr_s = scaler.fit_transform(X_tr)

    lam = 0.01
    w_s, b_s = fit_ridge_closed_form(X_tr_s, y_tr, lam=lam)
    sk = Ridge(alpha=len(X_tr_s) * lam).fit(X_tr_s, y_tr)

    assert np.allclose(w_s, sk.coef_, atol=1e-4)
    assert np.isclose(b_s, sk.intercept_, atol=1e-4)
```

> 📊 **Visual check (save to `assets/residuals_and_shrinkage.png`):** Plot (1) predicted vs. actual tip on the test set, and (2) Ridge vs. Lasso coefficient paths as $\lambda$ sweeps from $10^{-4}$ to $10^2$. Watch Lasso snap `passenger_count` to exact `0.0` while Ridge only shrinks it!

---

## 6. 💥 Break It! (3 Failure Experiments)

For each experiment: **write your prediction first**, run the cell in `lab.ipynb`, then explain what happened.

1. **Experiment A — The Unscaled Gradient Explosion:**  
   Add a feature `trip_seconds = trip_duration * 60` (values in thousands) alongside `passenger_count` (values `1..6`) and run `fit_ridge_gd(..., lr=0.05)` *without* `StandardScaler`.  
   - *Predict:* Will loss go down smoothly, crawl, or become `NaN`?  
   - *Why:* The loss bowl becomes an elongated canyon; a step size safe for `passenger_count` overshoots wildly along `trip_seconds`.

2. **Experiment B — The "Too Good To Be True" Leakage Trap:**  
   Include `total_amount` in `X` when predicting `tip_amount`.  
   - *Predict:* What will your test $R^2$ jump to? Should you celebrate and deploy this?  
   - *Why:* `total_amount = fare_amount + extra + mta_tax + tip_amount + tolls_amount`. You gave the model the answer inside the question! At inference time (before the rider tips), `total_amount` doesn't exist.

3. **Experiment C — Polynomial Degree 15 Overfit:**  
   Take 25 random taxi rides, fit `PolynomialFeatures(degree=15)` with `lam=0` vs. `lam=1.0`, and plot train RMSE vs. test RMSE.  
   - *Predict:* What happens to train RMSE vs. test RMSE at degree 15 with `lam=0`?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 Ridge objective and closed-form derivation
Minimize over $w \in \mathbb{R}^d$ (with centered $X, y$ so $b$ separates out as $\bar{y}$):
$$L(w) = \frac{1}{n}\|Xw - y\|_2^2 + \lambda \|w\|_2^2, \qquad \lambda \ge 0.$$
Expand and differentiate:
$$\nabla_w L(w) = \frac{2}{n} X^\top(Xw - y) + 2\lambda w = 0 \implies (X^\top X + n\lambda I) w = X^\top y.$$

**Why $(X^\top X + n\lambda I)$ is always invertible for $\lambda > 0$:**  
For any nonzero vector $v \in \mathbb{R}^d$,
$$v^\top (X^\top X + n\lambda I) v = \|Xv\|_2^2 + n\lambda \|v\|_2^2 \ge n\lambda \|v\|_2^2 > 0.$$
So the matrix is **strictly positive definite**, meaning all eigenvalues satisfy $\sigma_i^2 + n\lambda > 0$—even when $d > n$ or columns of $X$ are perfectly collinear!

### 7.2 SVD view: how Ridge shrinks directions
Let $X = U \Sigma V^\top$. Then:
$$\hat{w}_{\text{Ridge}} = \sum_{i=1}^{r} \frac{\sigma_i}{\sigma_i^2 + n\lambda} (u_i^\top y) v_i.$$
Directions with small singular values $\sigma_i$ (noisy, nearly collinear combinations) get damped by $\frac{\sigma_i^2}{\sigma_i^2 + n\lambda}$, while strong signal directions ($\sigma_i^2 \gg n\lambda$) are barely touched.

### 7.3 Why Lasso gives exact zeros ($L_1$ geometry)
Lasso solves $\min_w \frac{1}{n}\|Xw - y\|_2^2$ subject to $\|w\|_1 \le t$. The constraint region $\|w\|_1 \le t$ is a **diamond** (cross-polytope) with sharp corners on the coordinate axes. Expanding elliptical contours of MSE hit the corners first, setting coefficients to **exact $0$** (formally, $0$ enters the subgradient condition $\frac{2}{n}x_j^\top(Xw - y) \in [-\lambda, \lambda]$).

### 7.4 Assumptions & Computational Complexity
- **Assumptions:** Linearity in features, finite variance of noise, i.i.d. samples, and **no data leakage** between train and test splits.
- **Closed form (`np.linalg.solve`):** $O(nd^2 + d^3)$ time, $O(d^2)$ memory. Fast for $d \lesssim 10^4$, infeasible for $d = 10^6$.
- **Mini-batch SGD (batch size $B$):** $O(Bd)$ per step—scales linearly in $d$.

---

## 8. 🗣️ Explain It Back

Write both answers in `journal/YYYY-WW.md` without looking at the notes:
1. **Kid version (5 sentences max):** Explain linear regression, why we square errors, and the difference between Ridge and Lasso to a 12-year-old.
2. **Interview version:** *"Your Ridge model has 99.9% $R^2$ offline, and you notice $X^\top X$ was nearly singular before adding $\lambda$. Walk me through (a) how you verify it isn't leaking data, and (b) why adding $\lambda I$ fixes singularity."*

---

## 9. 🏆 Boss Fight (Arcade A2): The Taxi Tip Oracle

**Workflow (PACE — Plan · Analyze · Construct · Execute):**
- **Plan:** Define the prediction moment (trip ends, before tip is entered). List which columns of `2017_Yellow_Taxi_Trip_Data.csv` are legal at that moment and which must be dropped.
- **Analyze:** Run EDA on `tip_amount` vs. `payment_type`, `fare_amount`, `trip_distance`, and hour-of-day. Document at least 2 data quirks (e.g., cash tips = 0, negative fares).
- **Construct:** Build a `scikit-learn` `Pipeline` (`SimpleImputer` → `StandardScaler` → `Ridge` / `Lasso` with `GridSearchCV`), plus your scratch Ridge model.
- **Execute:** Report test MAE and RMSE, plot residuals, and write a 1-page **Model Card** (including the leakage check).

**Rubric (40 XP):** Correctness & passing tests (15) · Leakage & data-quirk catch (10) · Break-it write-up (10) · Clean code & 1-page summary (5).

---

## 10. 🔁 Recall Cards (`cards.csv`)

1. **Q:** Why does MSE square errors instead of just summing $(y - \hat{y})$?  
   **A:** Positive and negative errors would cancel out, and squaring penalizes large outliers more heavily while staying smooth/differentiable.
2. **Q:** What is the closed-form solution for Ridge regression?  
   **A:** $\hat{w} = (X^\top X + n\lambda I)^{-1} X^\top y$ (with $X, y$ centered or the intercept unpenalized).
3. **Q:** Why should the intercept $b$ NOT be regularized?  
   **A:** Penalizing $b$ shrinks predictions toward $0$ instead of the target mean $\bar{y}$, adding bias unrelated to feature complexity.
4. **Q:** Why is $(X^\top X + n\lambda I)$ always invertible when $\lambda > 0$?  
   **A:** For any $v \ne 0$, $v^\top(X^\top X + n\lambda I)v = \|Xv\|_2^2 + n\lambda\|v\|_2^2 > 0$ (strictly positive definite).
5. **Q:** Why does Lasso produce exact zeros while Ridge only shrinks weights?  
   **A:** Lasso's $L_1$ constraint ball has sharp corners on the coordinate axes where MSE ellipses tend to make first contact.
6. **Q:** When should you choose Gradient Descent over the Normal Equations?  
   **A:** When $d$ is large ($d \gtrsim 10^4$), because normal equations cost $O(nd^2 + d^3)$ vs. $O(Bd)$ per SGD step.
7. **Q:** Why does `StandardScaler` have to be fit *only* on the training split?  
   **A:** Fitting on the full dataset leaks test-set mean and variance into training, inflating validation metrics.
8. **Q:** Why is `sklearn.linear_model.Ridge(alpha=...)` not equal to `lam` when your loss divides MSE by $n$?  
   **A:** `sklearn` minimizes $\|Xw - y\|_2^2 + \alpha\|w\|_2^2$ (unaveraged), so $\alpha = n\lambda$.
9. **Q:** In the NYC Taxi dataset, why is `total_amount` a data leak when predicting `tip_amount`?  
   **A:** `total_amount` already includes `tip_amount` and is unknown before the rider tips.
10. **Q:** What happens to gradient descent if one feature is in meters ($10^4$) and another is in counts ($1$–$5$) without scaling?  
    **A:** The loss surface becomes an elongated canyon, forcing a tiny learning rate or causing oscillation/divergence.
