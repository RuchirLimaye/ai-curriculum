# Quest 01: LLM Fundamentals — Tokenization, Attention, Scaling & Memory Math

> **Chapter:** GenAI & LLMs · **XP:** 120 · **Time:** ~3.5 hours  
> **Prerequisites:** `04-deep-learning/07-transformers`  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md` (Week 1), [notes.md](notes.md).

---

## 1. 🎯 The Hook: How Does Next-Token Prediction Scale to Reasoning?

Every GPT-style LLM runs one core loop: given context tokens $t_1, \dots, t_n$, output a probability distribution over $t_{n+1}$. Yet three engineering choices determine whether that loop is fast, stable, and affordable:
1. **Tokenization & Sampling:** How raw text becomes subwords, and how **temperature** and **top-$p$** shape creativity vs. determinism.
2. **Compute-Optimal Scaling (Chinchilla):** Why a 70B model trained on 1.4T tokens beats a 175B model trained on 300B tokens.
3. **Precision & Memory Math:** Why a 7B model needs **14 GB** just to load in BF16—and **84–112+ GB** to train with Adam unless you shard or use PEFT.

---

## 2. 🧠 Core Transformer & Sampling Mechanics

```mermaid
flowchart LR
    Text["Raw Text"] --> BPE["Subword Tokenizer (BPE)"]
    BPE --> Emb["Token + Positional Embeddings"]
    Emb --> Attn["Causal Masked Self-Attention"]
    Attn --> Logits["LM Head Logits"]
    Logits --> Sample["Temperature + Top-p Sampling"]
```

- **BPE (Byte-Pair Encoding):** Starts from characters/bytes and iteratively merges the most frequent adjacent symbol pairs. Rare words split into known subwords instead of collapsing to `<UNK>`.
- **Architecture Families:**
  - *Encoder-only* (BERT): Bidirectional attention—great for embeddings and classification.
  - *Encoder-Decoder* (T5 / FLAN-T5): Bidirectional encoder + causal decoder—strong for seq2seq translation/summarization.
  - *Decoder-only* (GPT, Llama): Causal attention—universal next-token generator.
- **Causal Self-Attention:** Upper-triangular $-\infty$ mask prevents token $i$ from peeking at future tokens $j > i$:
  $$\text{Attn}(Q, K, V) = \text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + M_{\text{causal}}\right) V$$
- **Perplexity (PPL):** Exponential of average negative log-likelihood; lower PPL means less surprise on held-out text:
  $$\text{PPL} = \exp\!\left(-\frac{1}{N} \sum_{i=1}^{N} \log P(t_i \mid t_{<i})\right)$$
- **Temperature ($T$) & Top-$p$ (Nucleus):** Divide logits by $T$ before softmax ($T \to 0$ approaches greedy argmax; $T > 1$ flattens the distribution), then keep only the smallest sorted token prefix whose cumulative probability $\ge p$.

---

## 3. 📊 Chinchilla Scaling Laws & Compute Budgets

Training loss follows predictable power laws in **model parameters ($N$)**, **training tokens ($D$)**, and **compute ($C \approx 6 N D$ FLOPs)**. Compute is often measured in **PFLOP/s-days** ($1\text{ PFLOP/s-day} \approx 8\text{ V100 GPUs for 1 day}$; T5-XL 3B $\approx 100$, GPT-3 175B $\approx 3{,}700$).

- **The Chinchilla Discovery (Hoffmann et al., 2022):** Earlier giant models (like GPT-3 175B on 300B tokens) were **over-parameterized and under-trained**. Under a fixed compute budget, optimal pretraining balances parameters and tokens at roughly:
  $$D_{\text{opt}} \approx 20 \times N$$
  *(e.g., 70B parameters $\times 20 = 1.4\text{ trillion tokens}$).*
- **Inference caveat:** If you serve millions of queries, teams intentionally *over-train* smaller models (e.g., Llama-3 8B on 15T tokens—far past $20N$) to minimize inference latency while keeping quality high.
- **Domain Pretraining (BloombergGPT):** Blending 51% financial corpus + 49% general text follows Chinchilla sizing when specialized jargon (*mens rea*, *res judicata*, ticker shorthand) is underrepresented in general web scrapes.

---

## 4. 💾 Memory Math: FP32, FP16/BF16, INT8 & Adam States

A parameter's byte size depends on numeric precision:

| Format | Bytes / Param | 1B Model Weights | 7B Model Weights | Best Use |
|---|---|---|---|---|
| **FP32** | 4 bytes | 4 GB | 28 GB | Master weights / optimizer states |
| **FP16** | 2 bytes | 2 GB | 14 GB | Mixed-precision (narrower exponent range) |
| **BF16 (BFloat16)** | 2 bytes | 2 GB | 14 GB | **Training default** (keeps FP32 exponent range!) |
| **INT8** | 1 byte | 1 GB | 7 GB | **Inference quantization** (too coarse for raw grads) |

**Why training costs $\ge 6\times\text{–}16\times$ weight memory:**
For a model with $N$ parameters in mixed-precision Adam:
- Weights (BF16): $2N$ bytes
- Gradients (BF16): $2N$ bytes
- Adam optimizer states (FP32 master weights + momentum $m$ + variance $v$): $4N + 4N + 4N = 12N$ bytes
- **Total static state:** $16N$ bytes ($\approx 16\text{ GB}$ per 1B params, or **112 GB** for a 7B model *before* activations!). Even pure FP16/BF16 without FP32 master copies is $\ge 6\times$ weight size (~24 GB for 1B in FP32).

**Multi-GPU Sharding:** **DDP** replicates the entire model on every GPU (fails once $16N > \text{VRAM}$). **FSDP / ZeRO** shards optimizer states (Stage 1: ~4× savings), gradients (Stage 2: ~8×), and parameters (Stage 3: scales linearly with GPU count).

---

## 5. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `train_bpe_merges(corpus_words, num_merges)`: Learns BPE merge rules from scratch.
- `causal_attention(q, k, v)`: Scaled dot-product attention with upper-triangular $-\infty$ mask.
- `perplexity_from_probs(probs)`: Computes perplexity from next-token probabilities.
- `top_p_filter(logits, temperature, top_p)`: Applies temperature scaling and nucleus filtering.

---

## 6. 💥 Break It!

1. **Remove the Causal Mask:** Set $M_{\text{causal}} = 0$. Why does training loss plummet near zero while autoregressive generation collapses into garbage?
2. **FP16 Overflow Without BF16:** Why does FP16 underflow/overflow on large transformer gradients where BF16 stays stable? (Hint: exponent bits!)
3. **Zero Probability Token:** If $P(t_i \mid t_{<i}) = 0$, what happens to $\text{PPL}$?
