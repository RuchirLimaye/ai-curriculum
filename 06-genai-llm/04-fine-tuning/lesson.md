# Quest 04: Fine-Tuning, Catastrophic Forgetting, FLAN & LoRA/Soft Prompts

> **Chapter:** GenAI & LLMs · **XP:** 120 · **Time:** ~4 hours  
> **Prerequisites:** `06-genai-llm/01-llm-fundamentals`  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md` (Week 2: Instruction Fine-Tuning, FLAN, PEFT, LoRA, Prompt Tuning), [notes.md](notes.md).

---

## 1. 🎯 The Hook: Updating 0.1% of Weights Without Breaking the Brain

Full fine-tuning of a 7B model requires updating every parameter plus storing gradients and Adam states—easily **>112 GB of VRAM**—and risks **catastrophic forgetting**, where teaching the model to summarize chat logs erases its ability to write Python or answer trivia.

Modern adaptation solves both problems with **Multi-Task Instruction Tuning (FLAN)** and **Parameter-Efficient Fine-Tuning (PEFT)**—especially **LoRA**, **QLoRA**, and **Soft Prompts**.

---

## 2. 🧠 Instruction Fine-Tuning: Single-Task vs. Multi-Task (FLAN)

Unlike self-supervised pretraining on raw web text, **Instruction Fine-Tuning (SFT)** trains on `(instruction + input, target_response)` pairs:

- **Single-Task Fine-Tuning (500–1,000 examples):** Fast and effective for one narrow task (e.g., dialogue summarization on `SAMSum`), but carries high risk of **catastrophic forgetting**—overwriting general representations so unrelated tasks degrade.
- **Multi-Task Instruction Tuning (50,000–100,000+ examples):** Mixes diverse tasks and varied prompt templates simultaneously so the model learns *instruction-following* as a general skill.
  - **FLAN Family (Fine-Tuned Language Net):** `FLAN-T5` and `FLAN-PaLM` were trained across **473 datasets** spanning **146 task categories** (e.g., NLI, QA, translation, `SAMSum` dialogue summarization), turning base checkpoints into strong zero-shot instruction followers.
- **Mitigating Forgetting in Practice:** Either (1) replay 10–20% general instruction data alongside your domain dataset, or (2) use **PEFT** so base weights remain frozen.

---

## 3. 📐 LoRA Math & Architecture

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
- **Initialization:** $A \sim \mathcal{N}(0, \sigma^2)$ and $B = 0$, so at step 0, $\Delta W = B A = 0$ and the model starts identical to the pretrained checkpoint.
- **Parameter savings:** Full = $d_{\text{in}} \cdot d_{\text{out}}$ vs. LoRA = $r \cdot (d_{\text{in}} + d_{\text{out}})$.
  - *Example ($d=512, r=8$):* $262{,}144$ vs. $8{,}192$ (**32× fewer**). Applying rank $r \in [4, 32]$ (performance often plateaus around $r=16$) to attention $Q, V$ projections typically trains **<0.2%** of total weights—matching full fine-tuning ROUGE gains (`+0.17` vs `+0.19` on FLAN-T5) on a single GPU.
- **Zero-latency merging & multi-tenant swapping:** Merge $W_{\text{merged}} = W_0 + \frac{\alpha}{r} B A$ once for single-adapter serving, or keep tiny megabyte-sized adapters unmerged to hot-swap per customer.
- **QLoRA:** Quantizes frozen $W_0$ to **4-bit NormalFloat (NF4)** with double quantization and trains BF16 LoRA adapters on top, fitting 33B–70B fine-tuning onto a single 24–48 GB GPU.

---

## 4. 🔀 PEFT Showdown: LoRA vs. Soft Prompts (Prompt Tuning)

| Method | What Is Trained? | Trainable Params | Quality vs. Full SFT | Serving Advantage |
|---|---|---|---|---|
| **Full Fine-Tuning** | All $W_0$ weights | 100% | Baseline (100%) | No adapter overhead |
| **LoRA / QLoRA** | Low-rank $A, B$ matrices in attention/MLP | ~0.1%–1% | Near-identical across all sizes | Mergeable (zero latency) or hot-swappable |
| **Soft Prompts (Prompt Tuning)** | Continuous virtual token vectors prepended to input embeddings | ~0.001%–0.01% | Matches full SFT mainly at **$\ge 10\text{B}$** scale; lags on small models | Swap task vectors per batch item |

Soft prompts are **not** discrete English words—they are continuous embedding vectors learned by backprop while the entire Transformer remains frozen. For models under 10B parameters, **LoRA** is almost always the stronger default.

---

## 5. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `LoRALinear`: NumPy LoRA linear layer with frozen `W0`, trainable `A`, `B`, `forward(x)`, `backward(x, grad_out)`, `merge_weights()`, and `trainable_param_count()`.
- `lora_param_ratio(d_in, d_out, rank)`: Computes parameter compression ratio.

---

## 6. 💥 Break It!

1. **Zero-Init Both $A$ and $B$:** If $A = 0$ and $B = 0$, what are $\frac{\partial \mathcal{L}}{\partial A}$ and $\frac{\partial \mathcal{L}}{\partial B}$? (Symmetry trap—gradients stay zero forever!)
2. **High-LR Single-Task SFT:** Fine-tune all weights on 800 SQL examples with `lr=5e-4`. Why does general English QA collapse?
3. **Unmerged Adapters at High QPS:** Why does keeping $B A x$ separate hurt latency when you only serve one model, yet help when serving 50 customer-specific adapters?
