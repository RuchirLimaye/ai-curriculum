# Quest 03: Deep Learning for Vision (ResNet, FPN, ViT & Transfer Learning)

> **Chapter:** Computer Vision · **XP:** 120 · **Time:** ~4 hours  
> **Prerequisites:** `04-deep-learning/04-cnn-architectures`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` §3–8 & Part 3 (Training/ViT), [notes.md](notes.md).

---

## 1. 🎯 The Hook: Why Can't a 50-Layer Plain CNN Even Beat a 20-Layer One?

Stacking more `3x3` convolutions should make a network smarter, right? In practice, plain deep CNNs hit **degradation**: gradients vanish and training error *rises*. **ResNet** solved this with a simple identity shortcut ($y = F(x) + x$) that acts as a gradient highway. Meanwhile, **FPN** bridges shallow high-res edges with deep semantics, and **Vision Transformers (ViT)** drop local convolutions altogether to attend globally across image patches.

---

## 2. 🏗️ Backbone Architectures & Core Math

| Architecture | Core Mechanism | Strength | Tradeoff |
|---|---|---|---|
| **VGG** | Stacked $3\times 3$ convs | Two $3\times 3$ = $5\times 5$ RF with 18 vs. 25 params + 2× ReLU | Heavy FC layers, no skip connections |
| **ResNet** | Residual block $y = F(x) + x$ | Direct gradient path $\frac{\partial y}{\partial x} = 1 + \frac{\partial F}{\partial x}$ | Local inductive bias |
| **EfficientNet** | Compound scaling ($\alpha, \beta, \gamma$) | Balances depth, width, and resolution together | Slower memory-bound depthwise convs |
| **FPN** | Top-down + $1\times 1$ lateral fusion | Multi-scale features for small & large objects | Extra neck compute |
| **ViT** | Patch tokens + Self-Attention | Global context from layer 1 ($N = \frac{H}{P}\cdot\frac{W}{P}$) | Weak inductive bias; needs more data |

### Receptive Field Recurrence
For layer $l$ with kernel size $k_l$ and prior stride product $\prod_{i=1}^{l-1} s_i$:
$$r_l = r_{l-1} + (k_l - 1) \prod_{i=1}^{l-1} s_i$$
- **Effective Receptive Field (ERF):** Theoretical RF grows linearly with depth, but central pixels contribute exponentially more (Gaussian decay).
- **Transfer Learning Rule of Thumb:**
  - *Small dataset:* Freeze backbone (feature extraction), train only the head.
  - *Large dataset / domain shift:* Fine-tune deeper blocks with differential learning rates and strong data augmentation.

---

## 3. 🔨 Lab & Code Walkthrough

Explore [notes.md](notes.md), [worked-examples.md](worked-examples.md), and `code/`:
- Trace receptive field growth across stride-1 vs. stride-2 stages.
- Compare CNN parameter sharing & translation equivariance against ViT patch embeddings ($P\times P\times 3 \to D$) and multi-head self-attention.
- Run `tests/test_module.py` to verify backbone shape & receptive field calculations.

---

## 4. 💥 Break It!

1. **Remove Skip Connections in a 34-Layer Net:** Watch gradient norms in early layers collapse during backprop.
2. **Use Only the Deepest Feature Map ($C_5$) for Small-Object Detection:** A $16\times 16$ defect on a $640\times 640$ image shrinks to $0.5$ pixels at stride 32—why does FPN rescue it?
3. **Train a Vanilla ViT From Scratch on 1,000 Images:** Why does a ResNet beat it badly without ImageNet pretraining or strong augmentation?
