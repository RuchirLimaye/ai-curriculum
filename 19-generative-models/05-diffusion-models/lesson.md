# Quest 05: Un-blurring Noise (Diffusion Models / DDPM)

> **Chapter:** Generative Models · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `19-generative-models/03-variational-autoencoders`  
> **Sources:** Own notes (`Learnings/05_Generative_AI` §5, §8.3).

---

## 1. 🎯 The Hook: Sculpting a Statue Out of Pure Static

GANs try to paint an image in **one single leap**—fast, but unstable.
**Diffusion Models (DDPM)** take the opposite approach:
1. **Forward process:** Slowly sprinkle Gaussian noise onto data $x_0 \to x_1 \to \dots \to x_T \approx \mathcal{N}(0, I)$ until nothing is left but pure static.
2. **Reverse process:** Train a neural network $\varepsilon_\theta(x_t, t)$ to answer one simple question at every step: *"Which noise was just added?"*

Then start from pure static $x_T \sim \mathcal{N}(0, I)$ and subtract the predicted noise step-by-step—watching a crisp 2D shape emerge out of fog!

---

## 2. 🧸 Toy World: Forward Blur & Reverse Sculpting

```mermaid
flowchart LR
    X0["Clean Data x_0"] -->|"Forward q(x_t | x_0)"| XT["Pure Noise x_T ~ N(0,I)"]
    XT -->|"Reverse p_theta(x_{t-1} | x_t)"| X0hat["Generated Sample x_0"]
```

- **Closed-form jump:** You don't have to run $t$ loops to noise $x_0$! With $\bar{\alpha}_t = \prod_{s=1}^t (1 - \beta_s)$,
  $$x_t = \sqrt{\bar{\alpha}_t}\, x_0 + \sqrt{1 - \bar{\alpha}_t}\, \varepsilon, \quad \varepsilon \sim \mathcal{N}(0, I)$$
- **Simple Loss:** $\mathcal{L}_{\text{DDPM}} = \mathbb{E}_{t, x_0, \varepsilon}\big[\|\varepsilon - \varepsilon_\theta(x_t, t)\|_2^2\big]$.

---

## 3. ✋ Unplugged: 1 Forward & Reverse Step by Hand

Suppose $x_0 = [2.0, 0.0]$, $\bar{\alpha}_t = 0.64$ ($\sqrt{\bar{\alpha}_t} = 0.8$, $\sqrt{1 - \bar{\alpha}_t} = 0.6$), and $\varepsilon = [-1.0, 1.0]$:
1. **Forward jump:** $x_t = 0.8[2.0, 0.0] + 0.6[-1.0, 1.0] = \mathbf{[1.0, 0.6]}$.
2. **If network predicts $\hat{\varepsilon} = [-1.0, 1.0]$:** We can immediately estimate $\hat{x}_0$:
   $$\hat{x}_0 = \frac{x_t - \sqrt{1 - \bar{\alpha}_t}\hat{\varepsilon}}{\sqrt{\bar{\alpha}_t}} = \frac{[1.0, 0.6] - [ -0.6, 0.6 ]}{0.8} = \mathbf{[2.0, 0.0]}!$$

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `make_noise_schedule(T, beta_start, beta_end)` computes $\beta_t, \alpha_t, \bar{\alpha}_t$.
- `q_sample(x0, t, alpha_bar, eps)` executes the closed-form forward jump.
- `p_sample_step(x_t, t, eps_pred, betas, alphas, alpha_bars, z)` executes one DDPM reverse denoising step.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch sinusoidal-time-conditioned MLP $\varepsilon_\theta(x_t, t)$ on 2D Two-Moons points (`T = 40` diffusion steps).
- Plots the forward noising + reverse denoising trajectory in [assets/ddpm_2d.png](assets/ddpm_2d.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Schedule Too Small ($\beta_{\max} = 10^{-4}$):** Keep `T=40` with tiny $\beta$. *Predict:* Does $x_T$ actually reach $\mathcal{N}(0, I)$? (No—$\bar{\alpha}_T \gg 0$, so sampling from $\mathcal{N}(0, I)$ fails!)
2. **Zero Reverse Noise ($\sigma_t = 0$):** Drop the stochastic $z$ term in `p_sample_step`. *Predict:* Why does deterministic DDPM sampling differ from DDIM?
3. **Predict $x_0$ Without Time Embedding $t$:** Remove `t` from the network input. *Predict:* Why does the denoiser fail when $t=2$ looks different from $t=38$?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Forward Marginal:** $q(x_t \mid x_0) = \mathcal{N}\big(x_t;\, \sqrt{\bar{\alpha}_t} x_0,\, (1 - \bar{\alpha}_t) I\big)$.
- **Reverse Mean Parameterization (Ho et al. 2020):**
  $$\mu_\theta(x_t, t) = \frac{1}{\sqrt{\alpha_t}} \left( x_t - \frac{\beta_t}{\sqrt{1 - \bar{\alpha}_t}} \varepsilon_\theta(x_t, t) \right)$$
- **Score Matching Connection:** $\varepsilon_\theta(x_t, t) \approx -\sqrt{1 - \bar{\alpha}_t}\, \nabla_{x_t} \log p(x_t)$, unifying DDPMs with Langevin dynamics and score-based SDEs!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain how a diffusion model learns to paint by watching a picture get covered in TV static and learning to wipe the static away one tiny layer at a time.
2. **Interview version:** *"Why can DDPMs sample $x_t$ in closed form from $x_0$, what is the simplified noise-prediction objective, and why is diffusion slower at inference than GANs?"*

---

## 9. 🏆 Boss Fight: The 2D DDPM Denoiser

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
