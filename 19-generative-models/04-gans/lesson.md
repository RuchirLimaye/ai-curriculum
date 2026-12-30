# Quest 04: The Forger and the Detective (GANs)

> **Chapter:** Generative Models · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `19-generative-models/01-generative-foundations`  
> **Sources:** Own notes (`Learnings/05_Generative_AI` §4, §8.1).

---

## 1. 🎯 The Hook: Learning to Paint Without Ever Computing a Likelihood

VAEs are polite—they minimize pixel MSE, which makes images slightly blurry.
**Generative Adversarial Networks (GANs)** throw away likelihood completely and stage a **two-player game**:
- **Generator ($G$, the Forger):** Turns random noise $z \sim \mathcal{N}(0, I)$ into fake data $G(z)$.
- **Discriminator ($D$, the Detective):** Looks at real data $x$ and fake data $G(z)$, and outputs $D(x) \in (0, 1)$ = probability it's real.

As $D$ gets sharper at spotting fakes, $G$ is forced to produce razor-sharp samples!

---

## 2. 🧸 Toy World: The Minimax Tug-of-War

```mermaid
flowchart LR
    Z["Noise z ~ N(0,I)"] --> G["Generator G(z)"]
    G --> D["Discriminator D(.) -> Real/Fake"]
    X["Real Data x"] --> D
    D --> L["Minimax Game (Nash Equilibrium at D=0.5)"]
```

- **Optimal Detective:** At a fixed $G$, the best $D^*(x) = \frac{P_{\text{data}}(x)}{P_{\text{data}}(x) + P_G(x)}$.
- **Nash Equilibrium:** When $P_G = P_{\text{data}}$, the detective can do no better than guessing **$D^*(x) = 0.5$** everywhere!

---

## 3. ✋ Unplugged: Optimal Discriminator & Saturation by Hand

1. Suppose at point $x$, $P_{\text{data}}(x) = 0.6$ and $P_G(x) = 0.2$.
   - $D^*(x) = \frac{0.6}{0.6 + 0.2} = \mathbf{0.75}$ (detective leans "real").
2. Now suppose $G$ is terrible at the start so $D(G(z)) = 0.001$:
   - Minimax loss $\log(1 - D(G(z))) = \log(0.999) \approx 0$ has **nearly zero slope** (vanishing gradient!).
   - **Non-saturating trick:** Maximize $\log D(G(z))$ instead—big gradient when $D(G(z)) \approx 0$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `optimal_discriminator(p_data, p_gen)` computes $D^*(x)$.
- `discriminator_loss` and `generator_loss(d_fake, non_saturating=True/False)` implement both minimax and non-saturating GAN objectives in NumPy.
- `jensen_shannon_divergence(p, q)` verifies the theoretical minimax optimum $-\log 4 + 2 \cdot \text{JSD}(P_{\text{data}} \| P_G)$.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch MLP Generator & Discriminator on a 2D circle/ring distribution.
- Compares a well-trained GAN against a **mode-collapsed** GAN (under-trained $D$ / high $G$ LR) and saves [assets/gan_ring.png](assets/gan_ring.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Mode Collapse:** Train $G$ for 10 steps per $D$ step with high LR. *Predict:* What happens to the generated ring? (All points collapse to 1–2 spots that fool $D$!)
2. **Overpowered Discriminator:** Train $D$ to 100% accuracy before updating $G$. *Predict:* Why does $G$'s minimax gradient vanish?
3. **Saturating Minimax Loss:** Switch `non_saturating=False` early in training. *Predict:* Why does $G$ learn much slower when $D(G(z)) \approx 0$?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Minimax Objective:**
  $$\min_G \max_D V(D, G) = \mathbb{E}_{x \sim P_{\text{data}}}[\log D(x)] + \mathbb{E}_{z \sim P_z}[\log(1 - D(G(z)))]$$
- **Equivalence to Jensen-Shannon Divergence:** Substituting $D^*(x)$ gives:
  $$V(D^*, G) = -\log 4 + 2 \cdot D_{\text{JS}}(P_{\text{data}} \,\|\, P_G)$$
  which has its unique global minimum $-\log 4$ iff $P_G = P_{\text{data}}$.
- **Why Wasserstein GAN (WGAN)?** When $P_{\text{data}}$ and $P_G$ have disjoint supports, JSD is constant $\log 2$ (zero gradient), whereas Wasserstein-1 distance stays smooth!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain how a Forger and a Detective make each other better—and what happens if the Forger only learns to draw one single coin over and over (mode collapse).
2. **Interview version:** *"Derive the optimal discriminator $D^*(x)$, explain why GANs suffer from vanishing gradients and mode collapse, and how non-saturating loss / WGAN help."*

---

## 9. 🏆 Boss Fight: The 2D Ring GAN

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
