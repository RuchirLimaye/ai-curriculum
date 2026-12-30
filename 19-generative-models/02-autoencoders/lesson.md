# Quest 02: Squeeze and Rebuild (Autoencoders & Denoising)

> **Chapter:** Generative Models · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `19-generative-models/01-generative-foundations`, `04-deep-learning`  
> **Sources:** Own notes (`Learnings/05_Generative_AI` §3).

---

## 1. 🎯 The Hook: How Do You Teach a Network Without Labels?

Suppose you have 100,000 handwritten digits and **zero labels**. How can a neural network learn what makes a `"3"` look like a `"3"`?

Force it to **copy its own input through a tiny bottleneck**:
$$x \xrightarrow{\text{Encoder}} z \in \mathbb{R}^d \xrightarrow{\text{Decoder}} \hat{x} \approx x \quad (d \ll D)$$
If $d$ is small enough, the network cannot memorize pixels—it **must** discover stroke thickness, slant, and digit shape! Better yet, corrupt $x$ with noise $\tilde{x}$ and ask it to reconstruct clean $x$ (**Denoising Autoencoder**).

---

## 2. 🧸 Toy World: The Hourglass Bottleneck

```mermaid
flowchart LR
    X["Input x (64 dims)"] --> E["Encoder f(x)"]
    E --> Z["Bottleneck z (8 dims)"]
    Z --> D["Decoder g(z)"]
    D --> Xhat["Reconstruction x_hat (64 dims)"]
```

- **Undercomplete AE:** $d < D$ forces compression.
- **Denoising AE (DAE):** Feed $\tilde{x} = x + \varepsilon$, minimize $\|g(f(\tilde{x})) - x\|_2^2$. Even if $d \ge D$, it cannot learn the identity function because it must strip out the noise!
- **Why AEs aren't true generators yet:** The latent space $z$ has **holes**—pick a random $z \sim \mathcal{N}(0, I)$ and $g(z)$ often outputs garbage. (That's why Quest 03 introduces VAEs!)

---

## 3. ✋ Unplugged: 1 Linear Bottleneck Projection by Hand

Suppose data points lie on $x = [t, 2t]$ (1D line in 2D space), and we project to 1D along unit direction $u = [1/\sqrt{5}, 2/\sqrt{5}]$:
1. Input $x = [2, 4]$ → $z = u^\top x = \frac{2 + 8}{\sqrt{5}} = 2\sqrt{5}$.
2. Reconstruct $\hat{x} = u z = [2, 4]$ → **zero error**!
3. Corrupt input $\tilde{x} = [2.4, 3.8]$ → $z = \frac{2.4 + 7.6}{\sqrt{5}} = 2\sqrt{5}$ → $\hat{x} = [2, 4]$ (**denoised**!).

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `ae_forward_backward` trains a `tanh` bottleneck autoencoder in pure NumPy with MSE reconstruction loss.
- `train_denoising_ae_scratch` trains on noisy 1D/2D manifold points and verifies denoising reduces MSE.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch Denoising Autoencoder (`nn.Linear -> nn.ReLU -> nn.Linear(bottleneck) -> nn.ReLU -> nn.Linear -> nn.Sigmoid`) on `sklearn.datasets.load_digits` (8×8 images) corrupted with Gaussian noise.
- Saves clean vs. noisy vs. reconstructed digits to [assets/denoising_ae.png](assets/denoising_ae.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Identity Trap ($d = D$, no noise):** Set bottleneck dim = input dim with zero noise and no regularization. *Predict:* Why does reconstruction MSE hit ~0 while latent representations become useless?
2. **Bottleneck Too Narrow ($d = 1$ on digits):** Squeeze 64-dim digits into 1 scalar. *Predict:* What do all reconstructed digits look like? (Blurry averages!)
3. **Random Latent Sampling:** Sample $z \sim \mathcal{N}(0, I)$ from a plain AE decoder. *Predict:* Why do samples look worse than a VAE's?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Linear AE = PCA:** If $f(x) = W_e x$ and $g(z) = W_d z$ with MSE loss $\sum \|x_i - W_d W_e x_i\|_2^2$, the global optimum spans the **top-$d$ principal subspace** (exact PCA!).
- **Denoising Score Matching Link:** A denoising AE $r_\theta(\tilde{x})$ trained with $\mathbb{E}[\|r_\theta(\tilde{x}) - x\|_2^2]$ under Gaussian noise $\tilde{x} = x + \sigma \varepsilon$ estimates the score function:
  $$r_\theta(\tilde{x}) - \tilde{x} \approx \sigma^2 \nabla_{\tilde{x}} \log P(\tilde{x})$$
  (This deep insight directly bridges AEs to Diffusion Models in Quest 05!)

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why squeezing a picture through a tiny pinhole forces a neural network to learn the picture's most important parts.
2. **Interview version:** *"When is a linear autoencoder equivalent to PCA, why do denoising autoencoders prevent the identity trap, and why can't a vanilla autoencoder generate new samples reliably?"*

---

## 9. 🏆 Boss Fight: The Denoising Autoencoder

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
