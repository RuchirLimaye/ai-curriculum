# Quest 02: Micrograd — Build Your Own Autograd Engine (Backpropagation)

> **Chapter:** Deep Learning · **XP:** 120 · **Time:** ~6 hours  
> **Prerequisites:** `04-deep-learning/01-neural-network-fundamentals`  
> **Sources:** Own notes (`Learnings/02_Deep_Learning` §4).

---

## 1. 🎯 The Hook: How Does a Billion-Parameter Network Know Which Knob to Turn?

Imagine a soundboard with **1,000,000,000 knobs** (`weights`). You play one chord, and a meter says: *"Error = 4.72."*  
If you wiggle each knob one by one to see if the error goes up or down (finite differences), it takes **1,000,000,000 forward passes** per training step—completely impossible!

**Backpropagation** computes the exact sensitivity $\frac{\partial \mathcal{L}}{\partial w_i}$ for **all billion knobs simultaneously in a single backward pass**, costing roughly the same as **one** forward pass. Today you'll build a working **micrograd-style autograd engine** from scratch and verify it against PyTorch's `autograd`.

---

## 2. 🧸 Toy World: A Bucket Brigade Running Backward

```mermaid
flowchart LR
    X["x = 2.0"] --> MUL["* (z = x * w)"]
    W["w = -3.0"] --> MUL
    MUL --> ADD["+ (y = z + b)"]
    B["b = 1.0"] --> ADD
    ADD --> TANH["tanh(y)"]
    TANH --> L["Loss L"]
    L -. "dL/dL = 1" .-> TANH
    TANH -. "local grad: 1 - out^2" .-> ADD
    ADD -. "local grad: 1, 1" .-> MUL
```

- Every math operation is a **node in a DAG** (Directed Acyclic Graph).
- Forward pass computes values left-to-right and records **who created whom** (`_prev`) and **how to differentiate this op** (`_backward`).
- Backward pass walks the graph in **reverse topological order**, multiplying incoming gradients by each node's **local derivative** (the Chain Rule).

---

## 3. ✋ Unplugged: 1 Tiny Graph by Hand

Let $x = 2, w = -3, b = 1$, $y = x \cdot w + b$, and $L = y^2$:
1. **Forward:** $z = 2(-3) = -6$, $y = -6 + 1 = -5$, $L = (-5)^2 = \mathbf{25}$.
2. **Backward:**
   - $\frac{\partial L}{\partial L} = 1$
   - $\frac{\partial L}{\partial y} = 2y \cdot 1 = 2(-5) = \mathbf{-10}$
   - $\frac{\partial L}{\partial b} = 1 \cdot (-10) = \mathbf{-10}$, $\frac{\partial L}{\partial z} = 1 \cdot (-10) = -10$
   - $\frac{\partial L}{\partial w} = x \cdot \frac{\partial L}{\partial z} = 2(-10) = \mathbf{-20}$
   - $\frac{\partial L}{\partial x} = w \cdot \frac{\partial L}{\partial z} = (-3)(-10) = \mathbf{+30}$

Check: If $w$ increases by $+0.01$, $y$ increases by $+0.02$, and $L$ changes by $\approx -20(0.01) = -0.20$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `Value` class supporting `+`, `*`, `-`, `/`, `**`, `tanh()`, `relu()`, `exp()`, and `backward()` via iterative/recursive topological sort.
- Notice `self.grad += ...` (accumulation, not assignment!)—essential whenever a node fans out to multiple downstream consumers.
- `micro_mlp_loss()` builds a tiny neuron expression using `Value` and runs `.backward()`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- `torch_expression_grads()` evaluates the exact same computational graph using `torch.tensor(..., requires_grad=True)` and `.backward()`.
- `tests/test_quest.py` asserts `Value.grad` matches both finite differences and `torch.autograd` to `1e-6`.
- Generates [assets/backprop_grads.png](assets/backprop_grads.png) showing gradient magnitudes across layers for `Sigmoid` vs `Tanh` vs `ReLU` (visualizing vanishing gradients).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Overwrite Instead of Accumulate:** Change `self.grad += ...` to `self.grad = ...` in `Value.__add__` or `Value.__mul__`. *Predict:* What happens to `x.grad` in `y = x + x` or `y = x * x`? (It will be off by 2x!)
2. **Forget `zero_grad()`:** Call `loss.backward()` twice in a loop without resetting `grad = 0.0`. *Predict:* Why do the gradients double on step 2?
3. **Sigmoid Saturation:** Feed `z = 20.0` into `sigmoid(z)` and check `z.grad`. *Predict:* Why does the gradient vanish to $\approx 0$?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Multivariable Chain Rule:** For node $v$ with children $u \in \text{consumers}(v)$:
  $$\frac{\partial L}{\partial v} = \sum_{u \in \text{consumers}(v)} \frac{\partial L}{\partial u} \frac{\partial u}{\partial v}$$
- **Reverse-Mode vs. Forward-Mode AD:**
  - Forward-mode computes $\frac{\partial \mathbf{y}}{\partial x_i}$ in 1 pass per **input** ($O(d_{\text{in}})$ passes).
  - Reverse-mode (backprop) computes $\frac{\partial L}{\partial \mathbf{x}}$ in 1 pass per **output** ($O(d_{\text{out}})$ passes). Since deep learning has millions of inputs (weights) and 1 scalar output (loss $L$), reverse-mode is $10^6\times$ faster!
- **Memory-Compute Trade-off:** Forward activations must be retained until their backward node executes (motivating gradient checkpointing in large models).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why backprop is like passing blame backward in a relay race.
2. **Interview version:** *"Why do we use `+=` instead of `=` when accumulating gradients in an autograd engine, and why is reverse-mode autodiff preferred over forward-mode in deep learning?"*

---

## 9. 🏆 Boss Fight: The Autograd Arena

See [boss-fight/README.md](boss-fight/README.md) (build a `Value`-powered neuron that fits a target function).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
