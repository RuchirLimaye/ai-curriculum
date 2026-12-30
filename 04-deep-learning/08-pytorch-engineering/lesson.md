# Quest 08: Production Training Loops (PyTorch Engineering)

> **Chapter:** Deep Learning · **XP:** 120 · **Time:** ~6 hours  
> **Prerequisites:** `04-deep-learning/07-transformers`  
> **Sources:** Own notes (`Learnings/02_Deep_Learning` §6–8; `06_LLM_And_Transformers` §7.5, §24).

---

## 1. 🎯 The Hook: How Do You Train With Batch Size 64 When Only 8 Samples Fit in VRAM?

You want the smooth, low-variance gradients of `batch_size = 64`, but your GPU throws `CUDA OutOfMemoryError` above `batch_size = 8`.  
The fix? **Gradient Accumulation**: run 8 micro-batches of size 8, divide each loss by 8, call `.backward()` 8 times *without* calling `opt.zero_grad()`, and then call `opt.step()` once!  

Today you'll prove mathematically and empirically that **micro-batch accumulation == full-batch training**, build global L2 gradient clipping from scratch, and explore **AMP (Automatic Mixed Precision)** and `torch.compile`.

---

## 2. 🧸 Toy World: Saving Receipts Before Paying the Bill

```mermaid
flowchart LR
    MB1["Micro-batch 1<br/>loss / K -> backward()"] --> ACC["Accumulate .grad"]
    MB2["Micro-batch 2<br/>loss / K -> backward()"] --> ACC
    MBK["Micro-batch K<br/>loss / K -> backward()"] --> ACC
    ACC --> CLIP["clip_grad_norm_(max_norm)"]
    CLIP --> STEP["opt.step() -> opt.zero_grad()"]
```

- **Gradient Accumulation:** Exploits linearity of differentiation: $\nabla \left(\frac{1}{K}\sum_{k=1}^K L_k\right) = \frac{1}{K}\sum_{k=1}^K \nabla L_k$.
- **AMP (FP16/BF16):** Runs matmuls in 16-bit Tensor Cores (2× faster, half activation memory) while keeping master weights in FP32. FP16 requires **GradScaler** to prevent small gradients from underflowing to zero; BF16 has FP32's exponent range so it skips scaling!
- **`torch.compile`:** Fuses elementwise ops (e.g., `LayerNorm + GELU`) into single GPU kernels, cutting memory bandwidth bottlenecks.

---

## 3. ✋ Unplugged: Global L2 Gradient Clipping by Hand

Suppose a model has two parameter gradients: $g_1 = [3, 4]$ and $g_2 = [0, 0]$, and `max_norm = 2.5`:
1. Global norm: $\|g\|_2 = \sqrt{3^2 + 4^2 + 0 + 0} = \sqrt{25} = \mathbf{5.0}$.
2. Since $5.0 > 2.5$, scale factor $= \frac{2.5}{5.0} = \mathbf{0.5}$.
3. Clipped gradients: $g_1' = \mathbf{[1.5, 2.0]}$, $g_2' = [0, 0]$ (direction preserved, norm capped at `2.5`!).

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `accumulate_microbatch_grads()`: averages gradients across $K$ micro-batches.
- `clip_grad_norm_scratch()`: exact global L2 norm clipping across a list of gradient arrays.
- `simulate_fp16_loss_scaling()`: demonstrates why multiplying loss by $S = 1024$ rescues tiny gradients from FP16 underflow.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- `compare_full_vs_accumulated_pytorch()`: proves a full-batch PyTorch step produces the exact same gradients as `K=4` micro-batches.
- Generates [assets/pytorch_engineering.png](assets/pytorch_engineering.png) showing unclipped vs clipped gradient norms during unstable training.

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Forget `/ K` in Gradient Accumulation:** Accumulate `K=4` micro-batches without dividing loss by `4`. *Predict:* How much larger is your effective learning rate?
2. **Per-Parameter Clipping vs Global Norm Clipping:** Clip each tensor independently instead of global L2 norm. *Predict:* Why does per-tensor clipping distort the true gradient direction?
3. **FP16 Without Loss Scaling:** Represent `grad = 1e-6` in `float16`. *Predict:* What is `np.float16(1e-6)`? (Hint: FP16 min normal is `6.1e-5`!)

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Linearity of Accumulation:** For batch $B = \bigcup_{k=1}^K B_k$ of equal-sized micro-batches:
  $$\nabla_\theta \mathcal{L}(B) = \frac{1}{K} \sum_{k=1}^K \nabla_\theta \mathcal{L}(B_k)$$
- **Global Norm Clipping:**
  $$g \leftarrow g \cdot \min\left(1, \frac{c}{\|g\|_2 + \epsilon}\right), \quad \|g\|_2 = \sqrt{\sum_{p} \|g_p\|_2^2}$$
- **FP16 vs BF16:** FP16 = 1 sign, 5 exponent, 10 mantissa (range $\approx [6\times 10^{-5}, 65504]$); BF16 = 1 sign, 8 exponent, 7 mantissa (same dynamic range as FP32!).

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain gradient accumulation like carrying 64 bricks across a bridge in 8 trips of 8 bricks.
2. **Interview version:** *"Why does BF16 usually not need a GradScaler while FP16 does, and how does `torch.compile` speed up Transformer training without changing model math?"*

---

## 9. 🏆 Boss Fight: Memory-Budgeted Trainer

See [boss-fight/README.md](boss-fight/README.md) (implement a PyTorch training step with micro-batch accumulation + gradient clipping that matches full-batch updates).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
