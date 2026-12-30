# Quest 02: The Taxi Tip Oracle 🚕

> **Chapter:** Classical ML · **XP:** 100 · **Time:** ~6 hours · **Arcade:** A2 (Pilot 2 of 3)  
> **Prerequisites:** `02-mathematics-for-ai/01-linear-algebra`, `06-optimization`  
> **Sources:** Own notes (`Learnings/01_Machine_Learning` §1, §4, §5); 📚 Read alongside: *AI for Everyone* W2 ("Workflow of an ML project").

---

## 1. 🎯 The Hook: Can you guess the tip before the meter stops?

You're in a NYC Yellow Cab: **4.2 miles**, **18 minutes**, fare **\$17.50**. Before the rider taps the screen, can you predict the tip?

Your friend says *"20% of the fare!"*—but `2017_Yellow_Taxi_Trip_Data.csv` (22,699 real trips) reveals cash rides log `\$0.00` tips, airport flat-rates behave differently, and some rows have negative fares. Today you'll build the **Taxi Tip Oracle** from scratch, verify it against `scikit-learn`, **catch it cheating** with a data-leakage bug, and derive the exact math.

---

## 2. 🧸 Toy World: Fitting a Rubber Band to Pins on a Board

Stretch a stiff wire across nails $(x_i, y_i)$ with a rubber band from each nail to the wire. The wire settles where total rubber-band energy $\sum (y_i - \hat{y}_i)^2$ (**MSE**) is smallest.

| Method | Extra anchor on weights | Kid analogy |
|---|---|---|
| **OLS** | None | Free-range wire |
| **Ridge ($L_2$)** | $\lambda \sum w_j^2$ | **Bungee cord** to 0: shrinks smoothly, never hits exact 0 |
| **Lasso ($L_1$)** | $\lambda \sum \|w_j\|$ | **Tax per knob**: snaps weak features to exact `0` |

---

## 3. ✋ Unplugged: 1 Step of Gradient Descent With a Pencil

Three tiny rides: $(1, 2), (2, 4), (3, 6)$ (true line $y = 2x$). Start at $w=0, b=0, \eta=0.1$:
- Errors $e_i = \hat{y}_i - y_i = [-2, -4, -6]$.
- $\frac{\partial L}{\partial w} = \frac{2}{3}((-2)(1)+(-4)(2)+(-6)(3)) = -18.67$, $\frac{\partial L}{\partial b} = \frac{2}{3}(-12) = -8.0$.
- $w_{\text{new}} = 0 - 0.1(-18.67) = \mathbf{1.867}$, $b_{\text{new}} = \mathbf{0.80}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py): `ridge_loss_and_grad`, `fit_ridge_gd`, and `fit_ridge_closed_form` (never regularizing the bias $b$), verified against finite differences in [tests/test_quest.py](tests/test_quest.py).

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py): loads `_sources/datasets/2017_Yellow_Taxi_Trip_Data.csv`, splits train/test *before* `StandardScaler`, matches `sklearn.linear_model.Ridge(alpha=n*lam)` to `1e-4`, and plots [assets/residuals_and_shrinkage.png](assets/residuals_and_shrinkage.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Unscaled GD Explosion:** Add `trip_seconds = duration * 60` without `StandardScaler` and run `fit_ridge_gd(..., lr=0.05)`. *Predict* before running!
2. **The Leakage Trap:** Add `total_amount` to `X`. Watch test $R^2$ jump to `~0.99`—because `total_amount` already contains `tip_amount`!
3. **Degree-15 Overfit:** Fit `PolynomialFeatures(degree=15)` on 25 rides with `lam=0` vs. `lam=1.0`.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Closed form:** $\nabla_w\left(\frac{1}{n}\|Xw - y\|_2^2 + \lambda\|w\|_2^2\right) = 0 \implies (X^\top X + n\lambda I)\hat{w} = X^\top y$.
- **Always invertible for $\lambda > 0$:** $v^\top(X^\top X + n\lambda I)v = \|Xv\|_2^2 + n\lambda\|v\|_2^2 > 0$ for all $v \ne 0$.
- **SVD shrinkage:** $\hat{w}_{\text{Ridge}} = \sum_i \frac{\sigma_i}{\sigma_i^2 + n\lambda}(u_i^\top y)v_i$.
- **Lasso $L_1$ diamond:** Sharp corners on coordinate axes snap weak weights to exact $0$.
- **Complexity:** Normal equations $O(nd^2 + d^3)$ vs. mini-batch SGD $O(Bd)$ per step.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain MSE, Ridge, and Lasso to a 12-year-old.
2. **Interview version:** *"Your Ridge model gets 99.9% $R^2$ offline and $X^\top X$ was nearly singular before adding $\lambda$. How do you check for leakage, and why does $\lambda I$ fix singularity?"*

---

## 9. 🏆 Boss Fight (Arcade A2)

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
