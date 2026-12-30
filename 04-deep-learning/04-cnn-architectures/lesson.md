# Quest 04: Sliding Window Edge Detectors (CNN Architectures & Arcade A4)

> **Chapter:** Deep Learning · **XP:** 130 · **Time:** ~6 hours  
> **Prerequisites:** `04-deep-learning/03-optimization-and-training`  
> **Sources:** Own notes (`Learnings/02_Deep_Learning` §1 CNNs, §4.1 Residual Connections).

---

## 1. 🎯 The Hook: Why Would an MLP Need 300 Million Weights Just for One 1000×1000 Photo?

Flatten a `1000 × 1000 × 3` RGB photo into a vector: that's **3,000,000 inputs**. Connect it to just 100 hidden neurons and you already have **300,000,000 weights**—and if a cat moves 5 pixels to the right, the MLP has to re-learn it from scratch!

**Convolutional Neural Networks (CNNs)** exploit two superpowers of visual space:
1. **Locality:** Nearby pixels form edges and textures.
2. **Weight Sharing:** One `3 × 3` filter (just 9 weights!) slides across the entire image to detect vertical edges everywhere at once.

Today you'll code 2D multi-channel convolution from scratch, match `torch.nn.Conv2d` to `1e-6`, and train **Arcade A4: a real PyTorch Digit Recognizer**.

---

## 2. 🧸 Toy World: A Flashlight Sliding Across a Grid

```mermaid
flowchart LR
    IMG["Input Image (C_in × H × W)"] --> CONV["Sliding 3×3 Kernel<br/>(Weight Sharing)"]
    CONV --> RELU["ReLU Activation"]
    RELU --> POOL["2×2 MaxPool<br/>(Downsample + Invariance)"]
    POOL --> FEAT["Feature Maps -> Classifier"]
```

- **Kernel = Pattern Detector:** A `3 × 3` filter `[-1, 0, +1; -1, 0, +1; -1, 0, +1]` lights up wherever a vertical edge appears.
- **Receptive Field:** Stacking two `3 × 3` conv layers gives each neuron a `5 × 5` view of the original image with *fewer* parameters than one `5 × 5` layer!
- **ResNet Skip Connection ($y = F(x) + x$):** Lets gradients flow directly through identity highways in deep CNNs.

---

## 3. ✋ Unplugged: 1 Convolution Output by Hand

Given a `4 × 4` image, `3 × 3` kernel, `padding=0`, `stride=1`:
1. Output size: $O = \lfloor \frac{4 + 2(0) - 3}{1} \rfloor + 1 = \mathbf{2 \times 2}$.
2. Top-left patch `[[1, 0, 2], [0, 1, 0], [1, 0, 1]]` dotted with kernel `[[1, 0, -1], [1, 0, -1], [1, 0, -1]]`:
   $$(1\cdot 1 + 0 - 2) + (0 + 0 - 0) + (1\cdot 1 + 0 - 1) = -1 + 0 + 0 = \mathbf{-1}$$

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `conv2d_scratch()`: full `(N, C_in, H, W)` + `(C_out, C_in, kH, kW)` + bias + stride + zero-padding in pure NumPy.
- `maxpool2d_scratch()`: `2 × 2` spatial max pooling.
- `conv_output_size()`: exact formula $\lfloor (W + 2P - K) / S \rfloor + 1$.

---

## 5. 🏭 Real Tool on Real Data (Track B — Arcade A4)

See [src/real_tool.py](src/real_tool.py):
- `torch_conv2d()` runs `torch.nn.functional.conv2d` on the exact same weights and inputs to verify Track A == Track B.
- **Arcade A4 (Digit Recognizer):** Trains a compact PyTorch CNN on `sklearn.datasets.load_digits()` (`8 × 8` handwritten digits `0–9`), achieving > 95% test accuracy, and saves sample predictions + learned conv filters to [assets/cnn_digits_a4.png](assets/cnn_digits_a4.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Stride Too Large (`stride=4` on `3×3` kernel):** *Predict:* Why does the network skip pixels and miss thin strokes on `8×8` digits?
2. **Zero Padding Removed (`padding=0`) in a 5-Layer `3×3` CNN on `8×8` Images:** *Predict:* What happens to the spatial dimensions after 4 layers? ($8 \to 6 \to 4 \to 2 \to 0$ — crash!)
3. **Remove MaxPooling & Double Channel Width:** *Predict:* How do parameter count and translation sensitivity change?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **2D Cross-Correlation (PyTorch `Conv2d`):**
  $$Y[n, c_{\text{out}}, i, j] = b[c_{\text{out}}] + \sum_{c=0}^{C_{\text{in}}-1} \sum_{u=0}^{k_H-1} \sum_{v=0}^{k_W-1} X_{\text{pad}}[n, c, i\cdot S + u, j\cdot S + v] \cdot W[c_{\text{out}}, c, u, v]$$
- **Output Spatial Size:**
  $$H_{\text{out}} = \left\lfloor \frac{H + 2P - k_H}{S} \right\rfloor + 1$$
- **Receptive Field Growth:** $L$ stacked `3×3` (`stride=1`) layers have receptive field $1 + 2L$ with $9L \cdot C^2$ parameters vs $(1+2L)^2 C^2$ for a single large kernel.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain how a CNN finds digits using a sliding magnifying glass instead of memorizing every pixel separately.
2. **Interview version:** *"Why are two stacked 3×3 convolutions preferred over a single 5×5 convolution, and how do residual skip connections solve degradation in deep CNNs?"*

---

## 9. 🏆 Boss Fight: Arcade A4 — Digit Recognizer

See [boss-fight/README.md](boss-fight/README.md) (build a PyTorch CNN reaching ≥ 95% test accuracy on `load_digits`).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
