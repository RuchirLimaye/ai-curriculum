# Quest 03: Dreaming in a Smooth Space (VAEs & Arcade A6)

> **Chapter:** Generative Models · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `19-generative-models/02-autoencoders`  
> **Sources:** Own notes (`Learnings/05_Generative_AI` §3.1–3.9).

---

## 1. 🎯 The Hook: How Do You Turn an Autoencoder Into a Dreamer?

A plain autoencoder maps each image to a single sharp point $z$—leaving empty dead zones between clusters. Pick a random point in a dead zone and the decoder outputs static.

A **Variational Autoencoder (VAE)** fixes this in two strokes:
1. Map each input $x$ to a **cloud** $(\mu(x), \sigma(x))$ instead of a single dot.
2. Pull all clouds toward $\mathcal{N}(0, I)$ with **KL Divergence** so the latent space becomes a **smooth, gap-free map** you can walk across (**Arcade A6**)!

---

## 2. 🧸 Toy World: ELBO + Reparameterization Trick

```mermaid
flowchart LR
    X["Input x"] --> Enc["Encoder -> mu, log_var"]
    Eps["Noise eps ~ N(0, I)"] --> Rep["z = mu + sigma * eps"]
    Enc --> Rep
    Rep --> Dec["Decoder -> x_hat"]
    Enc --> KL["KL(q(z|x) || N(0,I))"]
```

- **Why Reparameterize?** You cannot backpropagate through a random sample $z \sim \mathcal{N}(\mu, \sigma^2)$. Writing $z = \mu + \sigma \odot \varepsilon$ moves randomness to $\varepsilon$ so gradients flow cleanly into $\mu$ and $\sigma$!
- **Arcade A6 (Latent Walk):** Grid-sample $z \in [-2, 2]^2$ and watch digits morph smoothly from one style to another.

---

## 3. ✋ Unplugged: 1 KL & Reparameterization Step by Hand

Suppose encoder outputs $\mu = [1.0, 0.0]$ and $\log \sigma^2 = [0.0, 0.0]$ ($\sigma = [1.0, 1.0]$), and $\varepsilon = [0.5, -0.5]$:
1. Sample: $z = [1.0, 0.0] + [1.0, 1.0] \odot [0.5, -0.5] = \mathbf{[1.5, -0.5]}$.
2. Closed-form KL to $\mathcal{N}(0, I)$:
   $$D_{\text{KL}} = -\frac{1}{2} \sum_j (1 + \log \sigma_j^2 - \mu_j^2 - \sigma_j^2) = -\frac{1}{2}\big((1 + 0 - 1 - 1) + (1 + 0 - 0 - 1)\big) = \mathbf{0.5}$$
3. Gradient $\frac{\partial z}{\partial \mu} = 1$, $\frac{\partial z}{\partial \sigma} = \varepsilon = [0.5, -0.5]$—both completely deterministic!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `reparameterize(mu, log_var, eps)` implements $z = \mu + \exp(0.5 \cdot \text{log\_var}) \odot \varepsilon$.
- `kl_divergence_gaussian(mu, log_var)` computes exact closed-form $D_{\text{KL}}(q(z|x) \,\|\, \mathcal{N}(0, I))$.
- `elbo_loss(x, x_hat, mu, log_var, beta=1.0)` combines reconstruction loss + $\beta \cdot \text{KL}$.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch 2D-latent VAE on `sklearn.datasets.load_digits` (8×8 digits).
- Generates an **Arcade A6** 10×10 latent-space walk across $[-2, 2]^2$ and saves [assets/vae_latent_walk.png](assets/vae_latent_walk.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Set $\beta = 0$ (Kill KL):** Zero out the KL term in `elbo_loss`. *Predict:* What does the VAE degenerate into? (A noisy plain autoencoder with holes in latent space!)
2. **Set $\beta = 100$ (Posterior Collapse):** Make KL huge. *Predict:* What do $\mu$ and $\sigma$ collapse to for every input? ($\mu \to 0, \sigma \to 1$, decoder ignores $z$!)
3. **Sample Without Reparameterization:** Draw `np.random.normal(mu, sigma)` directly. *Predict:* Why does `dLoss/dmu` vanish in autograd?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **ELBO Derivation (Evidence Lower Bound):**
  $$\log P(x) \ge \mathbb{E}_{q_\phi(z|x)}[\log P_\theta(x|z)] - D_{\text{KL}}(q_\phi(z|x) \,\|\, P(z)) = \text{ELBO}(\theta, \phi; x)$$
  with exact gap $\log P(x) - \text{ELBO} = D_{\text{KL}}(q_\phi(z|x) \,\|\, P(z|x)) \ge 0$.
- **Why Blurry Outputs?** Gaussian decoder likelihood $\log P(x|z) \propto -\|x - \hat{x}\|_2^2$ averages over plausible sharp edges, leading to mild blurriness compared to GANs/Diffusion.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why a VAE turns each picture into a fuzzy cloud instead of a single dot, and how that lets us smoothly morph between two pictures.
2. **Interview version:** *"Derive the ELBO from $\log P(x)$, explain the reparameterization trick, and diagnose posterior collapse."*

---

## 9. 🏆 Boss Fight: Arcade A6 — Smooth Latent Walk Generator

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
