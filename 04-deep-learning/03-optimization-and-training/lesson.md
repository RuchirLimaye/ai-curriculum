# Quest 03: Taming the Loss Landscape (Optimization & Training)

> **Chapter:** Deep Learning · **XP:** 120 · **Time:** ~6 hours  
> **Prerequisites:** `04-deep-learning/02-backpropagation`  
> **Sources:** Own notes (`Learnings/02_Deep_Learning` §5–8, §1–3 Training Pathologies).

---

## 1. 🎯 The Hook: Why Does Vanilla SGD Bounce Like a Pinball in a Canyon?

Picture a narrow, steep canyon (an ill-conditioned loss landscape): steep walls in $y$, gentle slope in $x$.  
- **Vanilla SGD** takes huge steps up and down the steep walls while crawling along the canyon floor.
- **Momentum** remembers its velocity so oscillations cancel out and downhill speed builds.
- **Adam** gives *every single parameter* its own adaptive step size using both first moment ($m_t$, direction) and second moment ($v_t$, scale).

Today you'll code **Adam**, **LayerNorm**, **RMSNorm**, and **Xavier/He initialization** from scratch, match PyTorch to `1e-6`, and watch why modern deep networks train smoothly.

---

## 2. 🧸 Toy World: Ball Rolling Down a Canyon + Thermostat Layers

```mermaid
flowchart LR
    G["Gradient g_t"] --> M["Momentum m_t<br/>(direction smoothing)"]
    G --> V["Variance v_t<br/>(adaptive scale)"]
    M --> U["Adam Update<br/>-lr * m_hat / (sqrt(v_hat) + eps)"]
    V --> U
```

- **Initialization (Xavier / He):** Sets initial weight variance so activations neither explode to $\infty$ nor collapse to $0$ at step 0.
- **Normalization (BatchNorm / LayerNorm / RMSNorm):** Acts like a thermostat between layers, re-centering/re-scaling activations so gradients stay healthy.
- **Dropout & Weight Decay:** Prevent co-adaptation and keep weights small (flat minima generalize better than sharp minima).

---

## 3. ✋ Unplugged: 1 Adam Step by Hand

Suppose $\theta_0 = 1.0$, gradient $g_1 = 2.0$, $\beta_1 = 0.9, \beta_2 = 0.999, \eta = 0.1, \epsilon = 10^{-8}$:
1. $m_1 = 0.9(0) + 0.1(2.0) = 0.2$
2. $v_1 = 0.999(0) + 0.001(2.0^2) = 0.004$
3. Bias correction: $\hat{m}_1 = \frac{0.2}{1 - 0.9} = \mathbf{2.0}$, $\hat{v}_1 = \frac{0.004}{1 - 0.999} = \mathbf{4.0}$
4. Update: $\theta_1 = 1.0 - 0.1 \cdot \frac{2.0}{\sqrt{4.0}} = 1.0 - 0.1(1.0) = \mathbf{0.9}$

Notice that regardless of whether $g_1 = 2.0$ or $g_1 = 200.0$, the first Adam step is always $\pm \eta$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `adam_step()`: exact bias-corrected Adam update in NumPy.
- `sgd_momentum_step()`: classical momentum update.
- `layer_norm()` & `rms_norm()`: normalization over the feature axis.
- `xavier_init()` & `he_init()`: variance-preserving weight initializers.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- `compare_adam_and_norms_with_pytorch()` verifies our scratch `adam_step`, `layer_norm`, and `rms_norm` against `torch.optim.Adam`, `nn.LayerNorm`, and `nn.RMSNorm`.
- Trains on an ill-conditioned 2D Rosenbrock/quadratic canyon and saves [assets/optimizer_comparison.png](assets/optimizer_comparison.png) comparing SGD vs Momentum vs Adam.

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Remove Adam Bias Correction:** Skip dividing by $(1 - \beta_1^t)$ and $(1 - \beta_2^t)$. *Predict:* What happens on step 1 when $m_0 = v_0 = 0$?
2. **Wrong Init for ReLU:** Use `std = 0.01` in a 15-layer ReLU network. *Predict:* Why do forward activations shrink to $10^{-30}$ before reaching the loss?
3. **BatchNorm with `batch_size=1`:** Try computing batch variance over 1 sample. *Predict:* Why do Transformers use **LayerNorm / RMSNorm** instead of BatchNorm?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Variance Propagation:** For $z = W x$ with independent zero-mean $W_{ij}, x_j$:
  $$\text{Var}(z_i) = n_{\text{in}} \text{Var}(W) \text{Var}(x)$$
  - Linear/Tanh: $\text{Var}(W) = \frac{1}{n_{\text{in}}}$ (Xavier).
  - ReLU zeros half the distribution ($\mathbb{E}[\text{ReLU}(z)^2] = \frac{1}{2}\text{Var}(z)$), so $\text{Var}(W) = \frac{2}{n_{\text{in}}}$ (He/Kaiming).
- **Adam Update:**
  $$m_t = \beta_1 m_{t-1} + (1 - \beta_1) g_t, \quad v_t = \beta_2 v_{t-1} + (1 - \beta_2) g_t^2$$
  $$\hat{m}_t = \frac{m_t}{1 - \beta_1^t}, \quad \hat{v}_t = \frac{v_t}{1 - \beta_2^t}, \quad \theta_t = \theta_{t-1} - \eta \frac{\hat{m}_t}{\sqrt{\hat{v}_t} + \epsilon}$$
- **RMSNorm:** Drops mean-centering from LayerNorm for ~10–15% speedup: $\text{RMSNorm}(x) = \frac{x}{\sqrt{\frac{1}{d}\sum x_i^2 + \epsilon}} \odot \gamma$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain the difference between SGD, Momentum, and Adam using a ball rolling down a hilly canyon.
2. **Interview version:** *"Why does He initialization have a factor of 2 compared to Xavier, and why do modern LLMs prefer RMSNorm + AdamW over BatchNorm + SGD?"*

---

## 9. 🏆 Boss Fight: Deep 12-Layer Stabilization

See [boss-fight/README.md](boss-fight/README.md) (stabilize a 12-layer network that fails without proper init + norm).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
