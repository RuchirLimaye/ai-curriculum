# Quest 02: The Slope Detective (Differential Calculus)

> **Chapter:** Mathematics for AI · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `01-linear-algebra`  
> **Sources:** Own notes (`Learnings/09_Maths_and_Stats` §4.1, §4.4, `Mathematics of Deep Learning` §3).

---

## 1. 🎯 The Hook: How Does a Network Know Which Way to Turn Its Knobs?

Suppose your neural network predicts `0.2` when the true answer is `1.0`. You have a weight $w_1$ buried two layers deep. If you nudge $w_1$ up by $+0.001$, does the error go **up** or **down**, and by how much?

- Without derivatives, you'd have to guess-and-check every weight one by one—impossible for a 70-billion-parameter model.
- With the **Chain Rule**, you compute the exact sensitivity of *every* weight in a single backward pass!

Today you'll trace the chain rule with a pencil, build a 1D differentiable MLP in 40 lines, match PyTorch's `autograd` to 7 decimal places, and watch sigmoid gradients vanish to zero.

---

## 2. 🧸 Toy World: A Row of Connected Gears

```mermaid
flowchart LR
    W1[Weight w1] -->|x| Z1[z1 = w1*x + b1]
    Z1 -->|sigmoid'| A1[a1 = sigmoid z1]
    A1 -->|w2| Y[y_hat = w2*a1 + b2]
    Y -->|y_hat - y| L[Loss L]
```

| Concept | Kid analogy | ML superpower |
|---|---|---|
| **Derivative $f'(x)$** | Speedometer on a car—or slope under your ski | Tells whether nudging a weight increases or decreases loss |
| **Chain Rule** | Connected gears: if gear A turns gear B by $2\times$ and B turns C by $3\times$, A turns C by $6\times$ | **Backpropagation** through arbitrarily deep layers |
| **Sigmoid $\sigma(z)$** | Soft on/off dimmer switch that flattens out at the ends | Smooth probability output, but flat ends kill gradients |
| **ReLU $\max(0, z)$** | One-way valve: passes positive signals unchanged, blocks negatives | Keeps gradients alive ($1\times$) in deep networks |

---

## 3. ✋ Unplugged: 1D Chain Rule by Hand

Let $x = 2$, $w_1 = 0.5$, $b_1 = 0$, $w_2 = 3$, $y_{\text{true}} = 2$, and $L = \frac{1}{2}(w_2 \sigma(w_1 x + b_1) - y_{\text{true}})^2$.

1. **Forward pass:**
   - $z_1 = 0.5(2) + 0 = 1.0$
   - $a_1 = \sigma(1.0) \approx 0.7311$
   - $\hat{y} = 3(0.7311) = 2.1933$, error $\hat{y} - y_{\text{true}} = +0.1933$.
2. **Backward pass (chain rule):**
   - $\frac{\partial L}{\partial \hat{y}} = \hat{y} - y_{\text{true}} = 0.1933$
   - $\frac{\partial L}{\partial w_2} = 0.1933 \cdot a_1 \approx \mathbf{0.1413}$
   - $\sigma'(1.0) = 0.7311(1 - 0.7311) \approx 0.1966$
   - $\frac{\partial L}{\partial w_1} = \frac{\partial L}{\partial \hat{y}} \cdot w_2 \cdot \sigma'(z_1) \cdot x = 0.1933 \cdot 3 \cdot 0.1966 \cdot 2 \approx \mathbf{0.2280}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `sigmoid`, `sigmoid_grad`, `relu`, `relu_grad` — core activation functions and their derivatives.
- `central_diff(f, x, eps)` — numerical finite-difference checker.
- `chain_rule_1d_mlp(...)` — explicit forward and reverse-mode chain rule pass.
- Verified in [tests/test_quest.py](tests/test_quest.py) against finite differences.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Runs the same 1D network in `torch.autograd` (`loss.backward()`) and asserts exact agreement with `chain_rule_1d_mlp`.
- Generates [assets/activations_and_vanishing_grad.png](assets/activations_and_vanishing_grad.png) comparing Sigmoid vs. ReLU derivatives and plotting how $0.25^L$ collapses gradients across 15 layers.

---

## 6. 💥 Break It! (3 Failure Experiments)

Predict what happens **before** running each experiment:

1. **Experiment A — Sigmoid Saturation:** Compute `sigmoid_grad(20.0)`. *Predict:* What happens to $\frac{\partial L}{\partial w_1}$ when $z_1 = 20$?
2. **Experiment B — Dead ReLU:** Compute `relu_grad(-5.0)`. *Predict:* If a neuron's pre-activation is negative for every sample in your dataset, can gradient descent ever revive it?
3. **Experiment C — Finite-Difference Cancellation:** Call `central_diff(sigmoid, 0.5, eps=1e-16)`. *Predict:* Why does `eps=1e-16` give `0.0` instead of `0.235`?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 Derivative as Linear Approximation
$$f'(x) = \lim_{h \to 0} \frac{f(x + h) - f(x)}{h}.$$
Taylor's theorem gives $f(x + h) = f(x) + f'(x)h + O(h^2)$. Central differences cancel the $O(h^2)$ term:
$$\frac{f(x + \epsilon) - f(x - \epsilon)}{2\epsilon} = f'(x) + O(\epsilon^2).$$

### 7.2 The Chain Rule (Derivation)
Let $y = f(u)$ and $u = g(x)$. For a small perturbation $\Delta x \neq 0$ with $\Delta u = g(x + \Delta x) - g(x)$:
$$\frac{\Delta y}{\Delta x} = \frac{\Delta y}{\Delta u} \cdot \frac{\Delta u}{\Delta x} \xrightarrow{\Delta x \to 0} \frac{dy}{dx} = \frac{dy}{du}\frac{du}{dx}.$$
For an $L$-layer scalar chain $x_L = f_L(f_{L-1}(\dots f_1(x_0)))$:
$$\frac{dx_L}{dx_0} = \prod_{l=1}^L f_l'(x_{l-1}).$$

### 7.3 Why Sigmoid Vanishes and ReLU Doesn't
- Since $\sigma'(z) = \sigma(z)(1 - \sigma(z)) \le \frac{1}{4}$ for all $z \in \mathbb{R}$, an $L$-layer sigmoid chain shrinks gradients by at least $(1/4)^L$ (and far worse when $|z|$ is large).
- $\text{ReLU}'(z) = \mathbf{1}_{z > 0}$ has derivative $1$ in the active region, avoiding exponential shrinkage—at the cost of zero gradient for $z < 0$ ("dead ReLU").

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain the chain rule and why deep sigmoid networks "forget" how to update early layers.
2. **Interview version:** *"Why do we use central finite differences $\frac{f(x+\epsilon)-f(x-\epsilon)}{2\epsilon}$ to unit-test backprop, and what goes wrong if $\epsilon$ is too large or too small?"*

---

## 9. 🏆 Boss Fight: The Autograd Chain

See [boss-fight/README.md](boss-fight/README.md). Implement the forward and backward pass for $L = \frac{1}{2}(\sigma(w_3 \tanh(w_2 x + b_2) + b_3) - y_{\text{true}})^2$ and pass `boss-fight/test_boss.py`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
