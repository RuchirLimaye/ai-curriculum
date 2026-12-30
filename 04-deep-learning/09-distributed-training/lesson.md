# Quest 09: DDP, FSDP & ZeRO-1/2/3 (Distributed Training)

> **Chapter:** Deep Learning · **XP:** 130 · **Time:** ~6 hours  
> **Prerequisites:** `04-deep-learning/08-pytorch-engineering`  
> **Sources:** Own notes (`Learnings/06_LLM_And_Transformers` §8 Scaling Laws, §26 Sparse vs Dense).

---

## 1. 🎯 The Hook: Why Can't a 70B-Parameter LLM Fit on One 80GB GPU?

Do the math for **70B parameters** in mixed-precision Adam:
- Weights (BF16): `2 bytes × 70B = 140 GB`
- Gradients (BF16): `2 bytes × 70B = 140 GB`
- Adam Optimizer States (FP32 master weights + $m$ + $v$): `12 bytes × 70B = 840 GB`
- **Total = 1,120 GB**—for a *single* replica before activations!

Today you'll simulate **DDP (Distributed Data Parallel)** gradient all-reduce from scratch, derive **ZeRO-1 / ZeRO-2 / ZeRO-3 (FSDP)** memory savings, and verify that $N$ DDP ranks produce the **exact same** update as 1 giant GPU.

---

## 2. 🧸 Toy World: Splitting the Data vs. Splitting the Model

```mermaid
flowchart LR
    DATA["Global Batch B"] --> R0["Rank 0: B/N"]
    DATA --> R1["Rank 1: B/N"]
    DATA --> RN["Rank N-1: B/N"]
    R0 --> AR["Ring All-Reduce<br/>Mean(grad_0..N-1)"]
    R1 --> AR
    RN --> AR
    AR --> SYNC["Identical Model Weights<br/>Across All N GPUs"]
```

- **DDP (Data Parallel):** Every GPU holds a full copy of weights, grads, and optimizer states, processes $B/N$ data, and averages gradients via **All-Reduce**.
- **ZeRO-1 / 2 / 3 (FSDP):** Eliminates redundant copies across $N$ GPUs:
  - **ZeRO-1:** Shard **Optimizer States** ($12\Psi / N$).
  - **ZeRO-2:** Shard **Optimizer States + Gradients** ($(12 + 2)\Psi / N$).
  - **ZeRO-3 / FSDP:** Shard **Optimizer States + Gradients + Weights** ($16\Psi / N$).
- **Tensor Parallelism (TP) & Pipeline Parallelism (PP):** Split individual matrix multiplies (intra-layer) or layers (inter-layer) when even 1 layer exceeds 1 GPU.

---

## 3. ✋ Unplugged: Memory Per GPU for a 7B Model on 8 GPUs

Let $\Psi = 7 \times 10^9$ parameters, $N = 8$ GPUs, mixed-precision Adam ($2 + 2 + 12 = 16$ bytes/param):
- **Standard DDP:** $16 \times 7\text{ GB} = \mathbf{112\text{ GB/GPU}}$ (OOM on 80GB A100!).
- **ZeRO-1:** $(2 + 2 + 12/8) \times 7 = 5.5 \times 7 = \mathbf{38.5\text{ GB/GPU}}$.
- **ZeRO-2:** $(2 + (2 + 12)/8) \times 7 = 3.75 \times 7 = \mathbf{26.25\text{ GB/GPU}}$.
- **ZeRO-3 (FSDP):** $(16 / 8) \times 7 = \mathbf{14.0\text{ GB/GPU}}$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `all_reduce_mean()`: simulates ring all-reduce gradient averaging across $N$ worker replicas.
- `zero_memory_gb()`: exact memory-per-GPU formula for DDP (Stage 0), ZeRO-1, ZeRO-2, and ZeRO-3.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- `simulate_ddp_pytorch()`: runs $N=4$ independent PyTorch model replicas on disjoint data shards, averages their gradients, and verifies exact match with a single full-batch PyTorch backward pass.
- Generates [assets/zero_memory.png](assets/zero_memory.png) visualizing per-GPU memory breakdown across DDP and ZeRO-1/2/3 for a 7B model on 8 GPUs.

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Forget Gradient Averaging in DDP:** Sum gradients across $N=8$ ranks without dividing by $N$. *Predict:* How does the effective learning rate change?
2. **Different Random Seeds Without Broadcast:** Initialize 4 DDP ranks with different weights and never sync at step 0. *Predict:* Why do the models diverge even if gradients are all-reduced?
3. **Slow Interconnect Under ZeRO-3:** Run ZeRO-3 over slow PCIe instead of NVLink. *Predict:* Why does ZeRO-3's extra `AllGather` (forward + backward) bottleneck throughput?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **DDP Equivalence:** For global batch $B = \bigsqcup_{r=0}^{N-1} B_r$ with equal shard sizes:
  $$\frac{1}{N}\sum_{r=0}^{N-1} \nabla_\theta \mathcal{L}(B_r) = \nabla_\theta \mathcal{L}(B)$$
- **Ring All-Reduce Bandwidth Cost:** Each GPU sends/receives $2 \frac{N-1}{N} \Psi$ elements—independent of $N$ as $N \to \infty$!
- **ZeRO Memory Formula (Mixed-Precision Adam, $16\Psi$ total):**
  $$M_{\text{DDP}} = 16\Psi, \quad M_{\text{ZeRO-1}} = 4\Psi + \frac{12\Psi}{N}, \quad M_{\text{ZeRO-2}} = 2\Psi + \frac{14\Psi}{N}, \quad M_{\text{ZeRO-3}} = \frac{16\Psi}{N}$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why 8 GPUs using ZeRO-3 can train a model that is way too big for 1 GPU.
2. **Interview version:** *"Compare DDP, ZeRO-1/2/3 (FSDP), Tensor Parallelism, and Pipeline Parallelism in terms of memory footprint and communication overhead."*

---

## 9. 🏆 Boss Fight: Multi-Rank DDP Simulator

See [boss-fight/README.md](boss-fight/README.md) (implement a multi-rank DDP step in PyTorch that matches single-GPU full-batch training).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
