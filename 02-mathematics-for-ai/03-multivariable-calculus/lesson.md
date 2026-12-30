# Quest 03: The Landscape Mapper (Multivariable Calculus)

> **Chapter:** Mathematics for AI · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `01-linear-algebra`, `02-differential-calculus`  
> **Sources:** Own notes (`Learnings/09_Maths_and_Stats` §4.2–4.3, §5.4, `Mathematics of Deep Learning` §2, §5).

---

## 1. 🎯 The Hook: Hiking a Million-Dimensional Mountain

In Quest 02 you walked a 1D line. Real neural networks live in **millions or billions of dimensions**: every weight is a compass direction, and the loss is the altitude.

- Which direction is **straight uphill**? The **Gradient** $\nabla f$.
- How do you pass error signals backward through matrices of weights? The **Multivariable Chain Rule** (**Backpropagation**).
- If the ground feels flat ($\nabla f = 0$), are you at the **bottom of a valley**, the **top of a peak**, or a **Pringles-chip saddle point**? The **Hessian** $H$ tells you!

Today you'll map gradients by hand, write 2-layer matrix backpropagation and a numerical Hessian in under 60 lines, match PyTorch `autograd` + `functional.hessian`, and hunt down saddle points.

---

## 2. 🧸 Toy World: Contour Lines, Uphill Arrows, and Pringles Chips

```mermaid
flowchart LR
    X[Input X] -->|W1, b1| Z1[Z1 = XW1 + b1]
    Z1 -->|ReLU| A1[A1]
    A1 -->|W2, b2| Y[y_hat = A1W2 + b2]
    Y -->|MSE| L[Loss L]
    L -.->|dL/dy_hat| Y
    Y -.->|W2^T| A1
    A1 -.->|Z1 > 0| Z1
    Z1 -.->|X^T| W1
```

| Concept | Kid analogy | ML superpower |
|---|---|---|
| **Partial Derivative** | Walking strictly East-West while freezing North-South | Sensitivity of loss to one weight at a time |
| **Gradient $\nabla f$** | The arrow pointing **straight uphill**, always $\perp$ to contour rings | $-\nabla f$ is the steepest downhill step |
| **Backprop Recursion** | Passing blame backward through transposed weight matrices $W^T$ | Reverse-mode autodiff for every deep network |
| **Hessian $H$** | A curvature scanner: bowl (all $+$), dome (all $-$), or Pringles saddle (mixed $\pm$) | Explains why high-dim DL gets stuck on saddle plateaus, not local minima |

---

## 3. ✋ Unplugged: Gradient & Hessian of $f(x, y) = x^2 - y^2 + 2x$

1. **Gradient:**
   $$\nabla f(x, y) = \begin{bmatrix} \frac{\partial f}{\partial x} \\ \frac{\partial f}{\partial y} \end{bmatrix} = \begin{bmatrix} 2x + 2 \\ -2y \end{bmatrix}.$$
2. **Critical point ($\nabla f = 0$):**
   $$2x + 2 = 0 \implies x = -1, \qquad -2y = 0 \implies y = 0 \quad \implies (-1, 0).$$
3. **Hessian:**
   $$H = \begin{bmatrix} \frac{\partial^2 f}{\partial x^2} & \frac{\partial^2 f}{\partial x \partial y} \\ \frac{\partial^2 f}{\partial y \partial x} & \frac{\partial^2 f}{\partial y^2} \end{bmatrix} = \begin{bmatrix} 2 & 0 \\ 0 & -2 \end{bmatrix}.$$
   Eigenvalues are $\lambda_1 = +2 > 0$ (curves up along $x$) and $\lambda_2 = -2 < 0$ (curves down along $y$) $\implies$ **Saddle point!**

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `numerical_gradient(f, x)` & `numerical_hessian(f, x)` — central finite-difference gradient and symmetric Hessian.
- `classify_critical_point(H)` — inspects `eigvalsh(H)` to label `"minimum"`, `"maximum"`, `"saddle"`, or `"degenerate"`.
- `two_layer_backprop(X, y, W1, b1, W2, b2)` — matrix-level forward and backward pass for a 2-layer ReLU MLP.
- Verified in [tests/test_quest.py](tests/test_quest.py) against finite differences.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Compares `two_layer_backprop` with `torch.autograd` and `numerical_hessian` with `torch.autograd.functional.hessian`.
- Generates [assets/gradient_field_and_saddle.png](assets/gradient_field_and_saddle.png) showing gradient vectors perpendicular to contour lines on a bowl and diverging around a saddle point.

---

## 6. 💥 Break It! (3 Failure Experiments)

Predict what happens **before** testing each failure mode:

1. **Experiment A — Missing Transpose in Backprop:** Replace `d_yhat @ W2.T` with `d_yhat @ W2` in `two_layer_backprop`. *Predict:* Does it crash on shape mismatch, or silently compute the wrong gradient when $W_2$ happens to be square?
2. **Experiment B — Hessian at a Non-Critical Point:** Evaluate `classify_critical_point(H)` for $f(x, y) = x^3 - 3x + y^2$ at $(2, 1)$. *Predict:* The Hessian is $\text{diag}(12, 2) > 0$, so is $(2, 1)$ a local minimum?
3. **Experiment C — Giant Finite-Difference Step:** Call `numerical_hessian` with `eps=0.5` on a nonlinear function. *Predict:* How badly does $O(\epsilon^2)$ truncation error distort curvature?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 Gradient & Directional Derivative
For differentiable $f: \mathbb{R}^d \to \mathbb{R}$, the directional derivative along unit vector $u$ is $D_u f(x) = \nabla f(x) \cdot u = \|\nabla f(x)\|_2 \cos\theta$, maximized when $u = \nabla f(x) / \|\nabla f(x)\|_2$ (steepest ascent) and zero along contour tangents ($\nabla f \perp \text{contours}$).

### 7.2 Matrix Backpropagation Recursion
For layer $l$ with $Z^{(l)} = A^{(l-1)} W^{(l)} + b^{(l)}$ and $A^{(l)} = \phi(Z^{(l)})$, define the error signal $\delta^{(l)} = \frac{\partial L}{\partial Z^{(l)}}$:
$$\delta^{(l)} = \left(\delta^{(l+1)} W^{(l+1)T}\right) \odot \phi'(Z^{(l)}),$$
$$\frac{\partial L}{\partial W^{(l)}} = A^{(l-1)T} \delta^{(l)}, \qquad \frac{\partial L}{\partial b^{(l)}} = \sum_{\text{batch}} \delta^{(l)}.$$

### 7.3 Second-Order Taylor & Hessian Classification
Near a critical point $x^*$ ($\nabla f(x^*) = 0$):
$$f(x^* + \Delta x) \approx f(x^*) + \frac{1}{2} \Delta x^T H(x^*) \Delta x.$$
By the spectral theorem, $H$ is symmetric with real eigenvalues $\lambda_1, \dots, \lambda_d$:
- All $\lambda_i > 0 \implies$ **local minimum** (strictly convex locally).
- All $\lambda_i < 0 \implies$ **local maximum** (strictly concave locally).
- Mixed signs ($\lambda_i > 0$ and $\lambda_j < 0$) $\implies$ **saddle point** (exponentially more common than local minima in high dimensions).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why the gradient points perpendicular to contour lines and what a saddle point feels like.
2. **Interview version:** *"Why are saddle points a bigger bottleneck than bad local minima in high-dimensional deep learning, and how do we detect them mathematically?"*

---

## 9. 🏆 Boss Fight: The Saddle Hunter

See [boss-fight/README.md](boss-fight/README.md). Build a critical-point analyzer that checks $\|\nabla f\| \approx 0$ before using Hessian eigenvalues to classify minima, maxima, and saddles, passing `boss-fight/test_boss.py`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
