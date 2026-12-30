# Quest 01: LLM Fundamentals (Tokenization, Causal Attention, Sampling, Perplexity)

> **Chapter:** GenAI & LLMs · **XP:** 100 · **Time:** ~3 hours  
> **Prerequisites:** `04-deep-learning/07-transformers`  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md` (Week 1), [notes.md](notes.md).

---

## 1. 🎯 The Hook: How Does a Next-Token Predictor Feel Like Reasoning?

Every GPT-style LLM does one thing repeatedly: given tokens $t_1, \dots, t_n$, output a probability distribution over $t_{n+1}$. Yet changing **temperature** or **top-$p$** turns the same weights from deterministic code-writer into creative storyteller, and **perplexity** tells you how surprised the model is by held-out text.

---

## 2. 🧠 Core Mechanics

```mermaid
flowchart LR
    Text["Raw Text"] --> BPE["Subword Tokenizer (BPE)"]
    BPE --> Emb["Token + Positional Embeddings"]
    Emb --> Attn["Causal Masked Self-Attention"]
    Attn --> Logits["LM Head Logits"]
    Logits --> Sample["Temperature + Top-p Sampling"]
```

- **BPE (Byte-Pair Encoding):** Iteratively merges the most frequent adjacent symbol pairs so rare words split into subwords instead of `<UNK>`.
- **Causal Self-Attention:** Lower-triangular mask ($-\infty$ above diagonal) ensures token $i$ cannot attend to future tokens $j > i$:
  $$\text{Attn}(Q, K, V) = \text{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}} + M_{\text{causal}}\right) V$$
- **Perplexity (PPL):** Exponential of average negative log-likelihood:
  $$\text{PPL} = \exp\!\left(-\frac{1}{N} \sum_{i=1}^{N} \log P(t_i \mid t_{<i})\right)$$
  Lower PPL = less surprise (a uniform guess over $V$ tokens has $\text{PPL} = V$).
- **Temperature ($T$) & Top-$p$ (Nucleus):** Divide logits by $T$ before softmax ($T \to 0$ approaches greedy argmax), then keep only the smallest prefix of sorted tokens whose cumulative probability $\ge p$.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `train_bpe_merges(corpus_words, num_merges)`: Learns BPE merge rules from scratch.
- `causal_attention(q, k, v)`: Scaled dot-product attention with upper-triangular $-\infty$ mask.
- `perplexity_from_probs(probs)`: Computes perplexity from next-token probabilities.
- `top_p_filter(logits, temperature, top_p)`: Applies temperature scaling and nucleus filtering.

---

## 4. 💥 Break It!

1. **Remove the Causal Mask:** Set $M_{\text{causal}} = 0$. Why does training loss drop to near zero while generation collapses? (Future-token leakage!)
2. **Set $T = 100.0$:** What happens to the probability distribution over the vocabulary?
3. **Zero Probability Token:** If $P(t_i \mid t_{<i}) = 0$, what happens to $\text{PPL}$?
