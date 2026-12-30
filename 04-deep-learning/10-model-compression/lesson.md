# Quest 10: Shrinking Giants (Model Compression & INT8 Quantization)

> **Chapter:** Deep Learning · **XP:** 130 · **Time:** ~6 hours  
> **Prerequisites:** `04-deep-learning/09-distributed-training`  
> **Sources:** Own notes (`Learnings/06_LLM_And_Transformers` §17 Quantization, §18 LoRA).

---

## 1. 🎯 The Hook: How Does a 140GB Model Fit Into 35GB (or Even 18GB) Without Losing Its Mind?

A 70B-parameter LLM in FP16 takes **140 GB** just for weights—it won't fit on a single 80GB A100, let alone a laptop!  
Yet **INT8 quantization** shrinks it **2×** (to 70 GB) and **INT4** shrinks it **4×** (to 35 GB), often with < 1% accuracy loss.

Today you'll build **manual INT8 symmetric quantization & dequantization** from scratch, measure **quantization error & SNR**, plot the **dequantization error distribution**, and compare **PTQ, QAT, Pruning, and Knowledge Distillation**.

---

## 2. 🧸 Toy World: Rounding Smooth Heights Onto Integer Ruler Ticks

```mermaid
flowchart LR
    W["FP32 Weights w"] --> SCALE["Scale s = max(|w|) / 127"]
    SCALE --> Q["Quantize: q = clip(round(w / s), -127, 127)"]
    Q --> STORE["Store 8-bit int8 (4x smaller than FP32!)"]
    STORE --> DQ["Dequantize: w_hat = q * s"]
    DQ --> ERR["Error e = w - w_hat"]
```

- **Symmetric INT8:** Zero maps to `0` (`zero_point = 0`), and values map to `[-127, 127]` using a single floating-point scale $s = \frac{\max(|w|)}{127}$.
- **Outlier Trap:** One single outlier weight of `10.0` when all other weights are in `[-0.5, 0.5]` forces $s$ to be 20× larger, crushing precision for 99.9% of weights (motivating **per-channel / group-wise** quantization and **SmoothQuant / AWQ**).
- **Other Compression Pillars:**
  - **Magnitude Pruning:** Zero out the smallest $|w|$ weights (unstructured sparsity vs 2:4 structured Tensor Core sparsity).
  - **Knowledge Distillation:** Train a small student to match a large teacher's soft logits (KL divergence with temperature $T$).

---

## 3. ✋ Unplugged: Manual INT8 Quantization by Hand

Suppose weight vector $w = [0.0, 0.635, -1.27]$:
1. $\max(|w|) = 1.27$.
2. Scale $s = \frac{1.27}{127} = \mathbf{0.01}$.
3. Quantize $q = \text{round}(w / s) = \mathbf{[0, 64, -127]}$ (stored as `int8`).
4. Dequantize $\hat{w} = q \cdot s = \mathbf{[0.0, 0.64, -1.27]}$.
5. Max quantization error: $|0.635 - 0.64| = \mathbf{0.005} = \frac{s}{2}$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `quantize_int8_symmetric(w)`: returns `(q_int8, scale)` with `q_int8.dtype == np.int8`.
- `dequantize_int8_symmetric(q, scale)`: reconstructs `float64`/`float32` weights.
- `quantization_snr_db(w, w_hat)`: computes Signal-to-Noise Ratio in dB.
- `magnitude_prune(w, sparsity)`: zeros out the smallest `sparsity` fraction of weights.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- `quantized_linear_comparison()`: quantizes a PyTorch `nn.Linear` layer's weights to INT8 (and simulated INT4) and measures output MSE & cosine similarity against FP32.
- Generates [assets/quantization_error.png](assets/quantization_error.png) showing **FP32 vs INT8 vs INT4 dequantization error** across weight values and bit-widths.

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Inject One Extreme Outlier (`w[0] = 50.0`):** *Predict:* What happens to the INT8 dequantization error of all the other normal weights `~N(0, 0.1)`?
2. **Naive PTQ to INT2 (`qmax = 1`):** *Predict:* Why does post-training quantization collapse at 2–3 bits without **QAT** (Quantization-Aware Training with Straight-Through Estimator)?
3. **Prune 95% Without Fine-Tuning:** *Predict:* Why does unstructured 95% pruning destroy accuracy unless followed by recovery fine-tuning?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Symmetric Uniform Quantization ($b$-bit, $q_{\max} = 2^{b-1}-1$):**
  $$s = \frac{\max(|x|)}{q_{\max}}, \quad q = \text{clip}\left(\text{round}\left(\frac{x}{s}\right), -q_{\max}, q_{\max}\right), \quad \hat{x} = q \cdot s$$
- **Worst-Case Rounding Error:** $|x - \hat{x}| \le \frac{s}{2}$ (uniform quantization noise has variance $\approx \frac{s^2}{12}$, giving $\approx 6\text{ dB}$ SNR gain per extra bit!).
- **Straight-Through Estimator (QAT):** Since $\text{round}(\cdot)$ has derivative $0$ almost everywhere, QAT approximates $\frac{\partial \hat{x}}{\partial x} \approx 1$ inside $[-q_{\max} s, q_{\max} s]$ during backprop.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain INT8 quantization like rounding heights to the nearest centimeter on a ruler so you can write them down in a tiny notebook.
2. **Interview version:** *"Why do outliers hurt per-tensor INT8 quantization, and how do per-channel quantization, SmoothQuant, and AWQ solve this for LLMs?"*

---

## 9. 🏆 Boss Fight: Per-Channel INT8 Quantized Linear

See [boss-fight/README.md](boss-fight/README.md) (implement per-channel INT8 quantization that beats per-tensor quantization on outlier-heavy weights).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
