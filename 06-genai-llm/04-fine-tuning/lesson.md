# Quest 04: Fine-Tuning & LoRA From Scratch

> **Chapter:** GenAI & LLMs · **XP:** 120 · **Time:** ~4 hours  
> **Prerequisites:** `06-genai-llm/01-llm-fundamentals`  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md` (Week 2: Instruction Fine-Tuning, PEFT, LoRA, QLoRA), [notes.md](notes.md).

---

## 1. 🎯 The Hook: Updating 0.1% of Weights to Match Full Fine-Tuning

Full fine-tuning of a 7B model requires storing weights, gradients, and Adam optimizer states—easily **>100 GB of VRAM**. **LoRA (Low-Rank Adaptation)** freezes the pretrained weight matrix $W_0$ and injects a tiny trainable low-rank bypass $B A$, cutting trainable parameters by **100×–1000×** while matching full fine-tuning quality—and merging cleanly back into $W_0$ for **zero inference latency overhead**.

---

## 2. 📐 LoRA Math

```mermaid
flowchart LR
    X["Input x (d_in)"] --> W0["Frozen W_0 (d_out x d_in)"]
    X --> A["Trainable A (r x d_in)<br/>Gaussian init"]
    A --> B["Trainable B (d_out x r)<br/>Zero init"]
    B --> Scale["Scale by alpha / r"]
    W0 --> Add(("+"))
    Scale --> Add
    Add --> Y["Output h (d_out)"]
```

- **Forward pass:**
  $$h = W_0 x + \frac{\alpha}{r} B A x$$
  where $W_0 \in \mathbb{R}^{d_{\text{out}} \times d_{\text{in}}}$ is frozen, $A \in \mathbb{R}^{r \times d_{\text{in}}}$, $B \in \mathbb{R}^{d_{\text{out}} \times r}$, and rank $r \ll \min(d_{\text{in}}, d_{\text{out}})$.
- **Initialization:** $A \sim \mathcal{N}(0, \sigma^2)$, $B = 0$, so at step 0, $\Delta W = B A = 0$ and the model starts identical to the pretrained checkpoint.
- **Parameter savings:**
  - Full: $d_{\text{in}} \cdot d_{\text{out}}$
  - LoRA: $r \cdot (d_{\text{in}} + d_{\text{out}})$
  - Example ($d=512, r=8$): $512 \times 512 = 262{,}144$ vs. $8 \times (512 + 512) = 8{,}192$ (**32× fewer**; in Transformers, $r=4\text{–}16$ on $Q, V$ projections is often <0.2% of model params).
- **Zero-latency merging:** At deployment, compute $W_{\text{merged}} = W_0 + \frac{\alpha}{r} B A$ once—no extra matrix multiply at inference!

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `LoRALinear`: NumPy LoRA linear layer with frozen `W0`, trainable `A`, `B`, `forward(x)`, `backward(x, grad_out)`, `merge_weights()`, and `trainable_param_count()`.
- `lora_param_ratio(d_in, d_out, rank)`: Computes parameter compression ratio.

---

## 4. 💥 Break It!

1. **Zero-Init Both $A$ and $B$:** If $A = 0$ and $B = 0$, what are the gradients $\frac{\partial \mathcal{L}}{\partial A}$ and $\frac{\partial \mathcal{L}}{\partial B}$? (Stuck at zero!)
2. **Catastrophic Forgetting:** Fine-tune on one narrow task with a high learning rate and no multitask mix. Why do general capabilities collapse?
3. **Unmerged Adapters in High-QPS Serving:** Why does keeping $B A x$ separate at inference hurt latency if you serve only one adapter?
