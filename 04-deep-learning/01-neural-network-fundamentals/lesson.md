# Quest 01: Build a Brain From Lego (Neural Network Fundamentals)

> **Chapter:** Deep Learning · **XP:** 100 · **Time:** ~6 hours · **Pilot:** 3 of 3  
> **Prerequisites:** `02-mathematics-for-ai/06-optimization`, `03-classical-ml/02-regression`  
> **Sources:** Own notes (`Learnings/02_Deep_Learning` §1–3).

---

## 1. 🎯 The Hook: Why Can't a Straight Line Solve XOR?

Draw four points on a square:
- `(0, 0)` → Blue (`0`)
- `(1, 1)` → Blue (`0`)
- `(0, 1)` → Red (`1`)
- `(1, 0)` → Red (`1`)

Try to draw **one single straight line** that separates Red from Blue. Go ahead—try for 30 seconds. **It's impossible!** That's the famous **XOR problem** that almost killed AI research in 1969.

Today you'll snap together just **two** simple linear Lego bricks with a bend (**activation function**) between them, watch your 45-line NumPy brain bend space to solve XOR, match PyTorch's exact gradients, and break it on purpose.

---

## 2. 🧸 Toy World: Folding Paper With Lego Neurons

```mermaid
flowchart LR
    X[Inputs x1, x2] --> H1[Hidden Neuron 1<br/>line + bend]
    X --> H2[Hidden Neuron 2<br/>line + bend]
    H1 --> O[Output Neuron<br/>combines both lines]
    H2 --> O
```

- A single neuron is just a **straight cut** ($w_1 x_1 + w_2 x_2 + b$) followed by a **bend** (activation like $\tanh$ or $\text{ReLU}(z) = \max(0, z)$).
- Without the bend, stacking 100 layers of straight lines is still just **one straight line** ($W_2(W_1 x) = (W_2 W_1) x$)!
- With the bend, the hidden layer **folds the paper** so Red and Blue land on opposite sides of one final cut.

---

## 3. ✋ Unplugged: 1 Perceptron Update by Hand

Suppose a single neuron has weights **$w = [0, 0]$, $b = 0$**, step $\eta = 1$, and sees `(x=[1, 1], y=1)`:
1. Predict: $z = 0(1) + 0(1) + 0 = 0 \implies \hat{y} = 0$ (since $z \le 0$).
2. Error: $(y - \hat{y}) = 1 - 0 = +1$.
3. Update: $w_{\text{new}} = [0, 0] + 1 \cdot [1, 1] = \mathbf{[1, 1]}$, $b_{\text{new}} = 0 + 1 = \mathbf{1}$.

Next time it sees `[1, 1]`, $z = 1 + 1 + 1 = 3 > 0 \implies \hat{y} = 1$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `mlp_forward_and_loss` and `mlp_backward` implement a 2-layer `tanh → sigmoid` MLP in ~30 lines of NumPy.
- `train_xor_scratch()` solves XOR (`[0, 1, 1, 0]`) to 100% accuracy.
- Verified against finite differences in [tests/test_quest.py](tests/test_quest.py).

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- `make_torch_mlp` copies the exact NumPy weights into `torch.nn.Sequential(nn.Linear, nn.Tanh, nn.Linear)` and `test_scratch_matches_pytorch_loss_and_grads` asserts loss and gradients match to `1e-6`.
- Trains a PyTorch MLP on 2D Moons and saves the decision boundary + loss curve to [assets/xor_and_moons.png](assets/xor_and_moons.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Zero-Init Symmetry Trap:** Set `W1 = np.zeros((2, 4))` in `train_xor_scratch`. *Predict:* Why do all 4 hidden neurons learn the *exact same thing* forever?
2. **Remove the Activation:** Delete `np.tanh` (`h1 = z1`). *Predict:* Can the network ever solve XOR, no matter how many steps you train?
3. **Exploding / Dead ReLU:** Replace `tanh` with `ReLU` and set `lr = 10.0`. *Predict:* What happens when all pre-activations become negative?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Why non-linearity is mandatory:** If $\sigma(z) = z$, then $W_L \cdots W_2 W_1 x = W_{\text{eff}} x$—depth collapses to rank-bounded linear regression.
- **Universal Approximation Theorem:** A single hidden layer with non-polynomial activation $\sigma$ and enough width can approximate any continuous function on a compact set $[0,1]^d$ to arbitrary $\varepsilon > 0$.
- **Initialization:** To keep activation variance $\text{Var}(h^{(l)}) \approx \text{Var}(x)$ across layers, use **Xavier/Glorot** ($\text{Var}(W) = \frac{1}{n_{\text{in}}}$ or $\frac{2}{n_{\text{in}}+n_{\text{out}}}$) for `tanh`/sigmoid, and **He/Kaiming** ($\text{Var}(W) = \frac{2}{n_{\text{in}}}$) for `ReLU` (since ReLU zeros out half the distribution).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why a neural network needs activation functions using the XOR puzzle.
2. **Interview version:** *"Why do we never initialize neural network weights to all zeros, and how do Xavier vs. He initialization prevent vanishing/exploding activations?"*

---

## 9. 🏆 Boss Fight: The Two-Moons Classifier

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
