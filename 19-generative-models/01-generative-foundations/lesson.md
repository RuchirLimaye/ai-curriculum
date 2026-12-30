# Quest 01: What Does It Mean to Generate? (Generative Foundations)

> **Chapter:** Generative Models · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `02-mathematics-for-ai`, `03-classical-ml`  
> **Sources:** Own notes (`Learnings/05_Generative_AI` §1–2).

---

## 1. 🎯 The Hook: Discriminative Draws a Fence; Generative Learns the Landscape

- **Discriminative ($P(y \mid x)$):** Draws a boundary between cats and dogs. Ask it to *draw a new cat* and it has no idea!
- **Generative ($P(x)$):** Learns the actual shape of the cat distribution in space so it can:
  1. **Score** how likely a new point $x$ is (**density estimation**).
  2. **Sample** brand-new synthetic points $x \sim P_\theta(x)$ (**generation**).

---

## 2. 🧸 Toy World: Fitting & Sampling a 2D Gaussian Mixture

```mermaid
flowchart LR
    Z["Pick cluster z ~ Categorical(pi)"] --> X["Sample x ~ N(mu_z, Sigma_z)"]
    X --> D["Evaluate log P(x) = log sum_k pi_k N(x | mu_k, Sigma_k)"]
```

- A single Gaussian can only make one elliptical blob.
- A **Gaussian Mixture Model (GMM)** mixes $K$ blobs—simple enough to compute **exact likelihood** AND **ancestral sampling**, yet rich enough to model multi-modal 2D clouds!

---

## 3. ✋ Unplugged: 1 Ancestral Sample & Likelihood Check by Hand

Suppose $\pi = [0.5, 0.5]$, $\mu_1 = [-2, 0]$, $\mu_2 = [+2, 0]$, $\sigma = 1$ (isotropic):
1. Flip a coin → lands on cluster `2` ($\mu_2 = [+2, 0]$).
2. Sample $\varepsilon \sim \mathcal{N}(0, I) = [0.3, -0.4]$ → $x = [2.3, -0.4]$.
3. At $x = [0, 0]$, both Gaussians contribute equally: $P(x) = 0.5 \mathcal{N}(0; -2, I) + 0.5 \mathcal{N}(0; 2, I)$—exact density!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `fit_gmm_em(X, k, steps)` learns mixture weights $\pi_k$, means $\mu_k$, and diagonal variances $\sigma_k^2$ via Expectation-Maximization in NumPy.
- `gmm_log_likelihood(X, weights, means, vars_)` computes exact log-likelihood.
- `sample_gmm(weights, means, vars_, n)` performs ancestral sampling.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Fits `sklearn.mixture.GaussianMixture(n_components=3, covariance_type="diag")` on a 3-cluster 2D dataset.
- Plots real data, density contours, and newly generated samples in [assets/gmm_sampling.png](assets/gmm_sampling.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Underfit with $K=1$:** Fit a 1-component Gaussian to 3 separated clusters. *Predict:* Where do most generated samples land? (In the empty space between clusters!)
2. **Variance Collapse:** Remove the variance floor (`1e-4`) when one component gets a single point. *Predict:* Why does log-likelihood blow up to $+\infty$?
3. **High-Dimensional Curse:** Try a 2D-style grid density estimator in $D = 784$ dimensions (MNIST). *Predict:* Why do we need VAEs, GANs, and Diffusion instead of GMMs for images?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Maximum Likelihood Estimation (MLE):**
  $$\theta^* = \arg\max_\theta \sum_{i=1}^{N} \log P_\theta(x_i) \iff \min_\theta D_{\text{KL}}(P_{\text{data}} \,\|\, P_\theta)$$
- **Explicit vs. Implicit Models:**
  - *Explicit:* Tractable $P_\theta(x)$ (GMM, Autoregressive) or lower bound (VAE).
  - *Implicit:* No tractable $P_\theta(x)$, only a sampler $x = G_\theta(z)$ (GAN).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain the difference between a model that sorts apples from oranges and a model that can *paint* a new apple.
2. **Interview version:** *"What is the difference between explicit density estimation and implicit generative models, and why does MLE minimize $D_{\text{KL}}(P_{\text{data}} \| P_\theta)$?"*

---

## 9. 🏆 Boss Fight: The 2D Density Sampler

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
