# Quest 06: Rolling Down the Hill (Optimization)

> **Chapter:** Mathematics for AI · **XP:** 100 · **Time:** ~5 hours · **Pilot:** 1 of 3  
> **Prerequisites:** `01-linear-algebra`, `02-differential-calculus`, `03-multivariable-calculus`  
> **Sources:** Own notes (`Learnings/09_Maths_and_Stats` §3, `02_Deep_Learning` §2).

---

## 1. 🎯 The Hook: Blindfolded in the Fog

You're dropped onto a foggy mountain at night. You can't see the valley floor—you can only feel the **slope under your boots** and take a step.

- Take **tiny steps**? You'll freeze before reaching the bottom.
- Take **giant leaps**? You'll jump clean across the valley and climb the *opposite* cliff!
- Walk into a **narrow canyon**? You'll bounce side-to-side off the canyon walls instead of moving forward.

Every neural network—from a 2-parameter line to a 70-billion-parameter LLM—learns by doing this exact foggy-mountain walk (**Gradient Descent**). Today you'll feel it with a pencil, build SGD + Momentum + Adam in 50 lines, match PyTorch's optimizer step-for-step, and deliberately make it explode.

---

## 2. 🧸 Toy World: A Marble, a Heavy Bowling Ball, and a Smart Hiker

```mermaid
flowchart LR
    G[Feel Slope ∇f] --> S[SGD: Marble<br/>Steps directly downhill]
    G --> M[Momentum: Bowling Ball<br/>Builds speed, smooths zig-zags]
    G --> A[Adam: Smart Hiker<br/>Adapts step size per direction]
```

| Optimizer | Kid analogy | What it tracks |
|---|---|---|
| **Gradient Descent (SGD)** | **Light marble**: stops immediately if slope is 0; bounces in narrow canyons | Current gradient $g_t$ |
| **Momentum** | **Heavy bowling ball**: remembers past velocity $v_t$, rolls straight through small bumps and zig-zags | Exponential average of gradients $v_t$ |
| **Adam** | **Smart hiker with per-axis shoes**: takes big steps on flat mud, tiny careful steps on steep rock | Mean $m_t$ **and** squared scale $v_t$ per parameter |

---

## 3. ✋ Unplugged: 2 Steps Down $f(x) = (x - 3)^2 + 1$

Start at **$x_0 = 0$**, learning rate **$\eta = 0.2$**. Derivative: $f'(x) = 2(x - 3)$.

1. **Step 1:** Slope at $x_0 = 0$ is $f'(0) = 2(0 - 3) = -6$.  
   $$x_1 = 0 - 0.2(-6) = \mathbf{1.2} \qquad (f(1.2) = 4.24)$$
2. **Step 2:** Slope at $x_1 = 1.2$ is $f'(1.2) = 2(1.2 - 3) = -3.6$.  
   $$x_2 = 1.2 - 0.2(-3.6) = \mathbf{1.92} \qquad (f(1.92) = 2.17)$$

Now try **$\eta = 1.1$** in your head from $x_0 = 0$:  
$x_1 = 0 - 1.1(-6) = 6.6 \implies f(6.6) = 13.96 > f(0) = 10$! You jumped *over* the minimum ($x^* = 3$) and ended up **higher** than where you started.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `quadratic_loss_and_grad(x, a, b)` — an elongated canyon $f(x, y) = \frac{1}{2}(a x^2 + b y^2)$.
- `run_sgd`, `run_momentum`, and `run_adam` — each under 20 lines of pure NumPy.
- Verified in [tests/test_quest.py](tests/test_quest.py) against finite differences.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Runs `torch.optim.SGD` (with and without momentum) and `torch.optim.Adam` on the same canyon landscape.
- Generates [assets/lr_landscapes.png](assets/lr_landscapes.png) comparing **too small** ($\eta=0.01$), **just right** ($\eta=0.15$), **oscillating** ($\eta=0.95$), and **Momentum vs. SGD** in a narrow canyon.
- `test_scratch_matches_pytorch` asserts our scratch SGD trajectory matches `torch.optim.SGD` to within `1e-5`!

---

## 6. 💥 Break It! (3 Failure Experiments)

Predict what happens **before** running each experiment in `src/real_tool.py`:

1. **Experiment A — The $\eta > 2/L$ Explosion:** On $f(x,y) = \frac{1}{2}(x^2 + 10 y^2)$, maximum curvature is $L = 10$. Set $\eta = 0.21 > 2/10$. *Predict:* Does $y$ converge, oscillate forever, or diverge to $\infty$?
2. **Experiment B — The Narrow Canyon Zig-Zag:** Set $a=1, b=50$ (condition number $\kappa = 50$) and run vanilla SGD vs. Momentum ($\beta = 0.9$) for 40 steps. *Predict:* Which one wastes energy bouncing along $y$?
3. **Experiment C — Saddle Point Trap:** Start at $(x_0, y_0) = (0.0, 1.0)$ on the saddle $f(x, y) = x^2 - y^2$. *Predict:* What happens if $x_0 = 0$ exactly?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 Why $\eta < \frac{2}{L}$ is the speed limit ($L$-smoothness)
If $\nabla f$ is $L$-Lipschitz ($\|\nabla f(u) - \nabla f(v)\| \le L\|u - v\|$), Taylor's theorem gives the **descent lemma**:
$$f(x - \eta \nabla f(x)) \le f(x) - \eta\left(1 - \frac{L\eta}{2}\right)\|\nabla f(x)\|_2^2.$$
- For guaranteed descent, we need $1 - \frac{L\eta}{2} > 0 \iff \mathbf{\eta < \frac{2}{L}}$.
- The **optimal fixed step** minimizing the quadratic bound is $\mathbf{\eta^* = \frac{1}{L}}$, giving decrease $\frac{1}{2L}\|\nabla f(x)\|^2$ per step.

### 7.2 Condition number $\kappa = L / \mu$
For $\mu$-strongly convex, $L$-smooth functions ($0 < \mu I \preceq \nabla^2 f \preceq L I$), GD converges linearly:
$$f(x_t) - f(x^*) \le \left(1 - \frac{\mu}{L}\right)^t (f(x_0) - f(x^*)) = \left(1 - \frac{1}{\kappa}\right)^t (f(x_0) - f(x^*)).$$
If $\kappa = 1000$ (a skinny canyon), GD needs $O(\kappa \log(1/\varepsilon))$ steps! Feature scaling (`StandardScaler`) shrinks $\kappa$ toward $1$.

### 7.3 Momentum & Adam update rules
- **Momentum:** $v_t = \beta v_{t-1} + \nabla f(x_{t-1}), \quad x_t = x_{t-1} - \eta v_t$ (improves dependence from $\kappa$ to $\sqrt{\kappa}$ on quadratics).
- **Adam:** tracks $m_t = \beta_1 m_{t-1} + (1-\beta_1)g_t$ and $v_t = \beta_2 v_{t-1} + (1-\beta_2)g_t^2$, bias-corrects $\hat{m}_t = m_t/(1-\beta_1^t)$, $\hat{v}_t = v_t/(1-\beta_2^t)$, and updates $x_t = x_{t-1} - \eta \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon}$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain Gradient Descent, learning rate too high vs. too low, and Momentum to a 12-year-old.
2. **Interview version:** *"Why does feature scaling speed up Gradient Descent on linear regression, and how does condition number $\kappa$ explain it?"*

---

## 9. 🏆 Boss Fight: The Canyon Navigator

See [boss-fight/README.md](boss-fight/README.md). Build a **Gradient Descent & Momentum Optimizer** that escapes a $\kappa=100$ canyon and finds the Rosenbrock valley minimum $(1, 1)$ within `1e-3`, passing `boss-fight/test_boss.py`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
