# Quest 07: Tiny GPT & Arcade A5 (Transformers)

> **Chapter:** Deep Learning · **XP:** 150 · **Time:** ~8 hours  
> **Prerequisites:** `04-deep-learning/06-attention-mechanisms`  
> **Sources:** Own notes (`Learnings/06_LLM_And_Transformers` §4–6, §14–15, §19–21).

---

## 1. 🎯 The Hook: How Does One Block Turn Raw Characters Into Shakespeare?

Take **Causal Self-Attention** (from Quest 06), wrap it in **Pre-LayerNorm + Residual Skip**, stack a **2-layer Feed-Forward Network (FFN)** right after it, and add **Positional Encoding** so the model knows word order.

That's literally a **GPT Transformer Block**! Stack a few of them, train on next-token prediction ($\mathcal{L} = -\log P(x_{t+1} \mid x_{\le t})$), and you have an autoregressive language model. Today you'll build a **Tiny GPT block from scratch**, verify strict causal masking, and train **Arcade A5: Tiny Shakespeare GPT**.

---

## 2. 🧸 Toy World: The Residual Stream Highway

```mermaid
flowchart LR
    TOK["Token + Pos Emb"] --> LN1["Pre-LN / RMSNorm"]
    LN1 --> ATTN["Causal Multi-Head<br/>Self-Attention"]
    TOK --> ADD1["+ Residual"]
    ATTN --> ADD1
    ADD1 --> LN2["Pre-LN / RMSNorm"]
    LN2 --> FFN["FFN / SwiGLU<br/>(4x expand -> contract)"]
    ADD1 --> ADD2["+ Residual"]
    FFN --> ADD2
    ADD2 --> HEAD["LM Head -> Next Token Logits"]
```

- **Attention = Communication** (tokens exchange information across positions).
- **FFN = Computation** (each token thinks independently in a 4× wider hidden space).
- **Residual Stream ($x + \text{sublayer}(x)$):** Information flows straight from input to output, with each block adding small refinements.
- **Modern Upgrades (Llama/GPT-style):** **Pre-LN + RMSNorm**, **RoPE** (rotary position embeddings), **SwiGLU** activation, **GQA** (Grouped-Query Attention), **KV-Caching** for $O(1)$-per-step decoding, and **MoE** (sparse routing).

---

## 3. ✋ Unplugged: Next-Token Prediction & KV-Cache Savings

Suppose the prompt has $T = 1000$ tokens and we generate 1 new token:
- **Without KV-Cache:** Recompute $K, V$ for all 1001 tokens $\implies O(T^2)$ total work across $T$ generated tokens.
- **With KV-Cache:** Reuse cached $K_{1:1000}, V_{1:1000}$ and compute only $q_{1001}, k_{1001}, v_{1001} \implies O(T)$ per step!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `sinusoidal_positional_encoding(T, D)`: classic $\sin/\cos$ wavelength table.
- `gelu_scratch(x)`: exact/tanh-approx GELU activation.
- `tiny_gpt_block_scratch()`: Pre-LN causal multi-head attention + residual + Pre-LN FFN + residual in pure NumPy.

---

## 5. 🏭 Real Tool on Real Data (Track B — Arcade A5)

See [src/real_tool.py](src/real_tool.py):
- `TinyShakespeareGPT(nn.Module)`: character-level decoder-only Transformer with token + positional embeddings, Pre-LN Transformer blocks, causal mask, and `generate()` sampling.
- Trains on a built-in Tiny Shakespeare corpus and saves the training loss curve + generated text sample to [assets/tiny_shakespeare_a5.png](assets/tiny_shakespeare_a5.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Remove Positional Embeddings:** Zero out `pos_emb`. *Predict:* Why does attention become a "bag of tokens" that can't tell `"dog bites man"` from `"man bites dog"`?
2. **Post-LN Without Warmup:** Move LayerNorm *after* the residual add in a deep stack. *Predict:* Why do gradients near the output explode while early layers stagnate?
3. **Temperature = 0 vs Temperature = 5.0:** Change sampling temperature during `generate()`. *Predict:* Why does `T -> 0` repeat loops while `T = 5.0` outputs gibberish?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Pre-LN Decoder Block:**
  $$h = x + \text{CausalMHA}(\text{LN}(x)), \quad y = h + \text{FFN}(\text{LN}(h))$$
- **Autoregressive Cross-Entropy Objective:**
  $$\mathcal{L}(\theta) = -\frac{1}{T} \sum_{t=1}^{T} \log P_\theta(x_{t+1} \mid x_1, \dots, x_t)$$
- **SwiGLU FFN (Llama):** $\text{SwiGLU}(x) = (\text{SiLU}(x W_1) \odot x W_3) W_2$ (3 matrices, usually $\frac{8}{3}d$ hidden size to match parameter count).
- **RoPE (Rotary Position Embedding):** Rotates $Q_m, K_n$ by angles $m\theta, n\theta$ so $Q_m^\top K_n$ depends only on relative offset $(m - n)$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain what the Attention step vs. the FFN step does inside a GPT block.
2. **Interview version:** *"Explain the difference between Pre-LN and Post-LN, why LLMs use KV-caching at inference time, and how RoPE + GQA improve long-context generation."*

---

## 9. 🏆 Boss Fight: Arcade A5 — Tiny Shakespeare GPT

See [boss-fight/README.md](boss-fight/README.md) (train a character-level GPT that drops loss below 1.5 and generates coherent Shakespearean text).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
