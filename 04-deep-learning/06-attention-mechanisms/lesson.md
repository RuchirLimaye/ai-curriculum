# Quest 06: Dynamic Search (Attention Mechanisms)

> **Chapter:** Deep Learning · **XP:** 130 · **Time:** ~6 hours  
> **Prerequisites:** `04-deep-learning/05-sequence-models`  
> **Sources:** Own notes (`Learnings/06_LLM_And_Transformers` §1–3, §16 Flash Attention).

---

## 1. 🎯 The Hook: Why Read a Book One Word at a Time When You Can Look at Every Word at Once?

In an RNN, word #1 has to pass through 99 hidden states just to reach word #100. That's **O(T) path length** and **zero parallelism**.

**Self-Attention** gives every token a **direct, O(1) highway** to every other token in the sequence!  
In this quest, you'll build **Scaled Dot-Product Attention** and **Multi-Head Attention** from scratch, verify exact agreement with `torch.nn.functional.scaled_dot_product_attention`, and plot an **attention heatmap** showing how tokens route information.

---

## 2. 🧸 Toy World: A Fuzzy Database Lookup (Query, Key, Value)

```mermaid
flowchart LR
    X["Token Embeddings X"] --> Q["Query Q = X W_Q<br/>(What am I looking for?)"]
    X --> K["Key K = X W_K<br/>(What do I contain?)"]
    X --> V["Value V = X W_V<br/>(What info do I carry?)"]
    Q --> DOT["Scores = Q K^T / sqrt(d_k)"]
    K --> DOT
    DOT --> MASK["Optional Causal Mask<br/>(-inf for future tokens)"]
    MASK --> SM["Softmax -> Attention Weights"]
    SM --> OUT["Output = Weights @ V"]
    V --> OUT
```

- **Dot product $Q K^\top$:** Measures similarity between what token $i$ is *asking for* ($Q_i$) and what token $j$ *advertises* ($K_j$).
- **Scaling by $\frac{1}{\sqrt{d_k}}$:** Prevents dot products from growing huge when $d_k$ is large, which would saturate `softmax` into a one-hot spike with near-zero gradients.
- **Multi-Head Attention:** Splits $d_{\text{model}}$ into $h$ subspaces ($d_k = d_{\text{model}} / h$) so different heads can track syntax, coreference, and position simultaneously.

---

## 3. ✋ Unplugged: 2×2 Attention by Hand

Suppose $Q = \begin{bmatrix}1 & 0 \\ 0 & 1\end{bmatrix}, K = \begin{bmatrix}1 & 0 \\ 1 & 1\end{bmatrix}, V = \begin{bmatrix}10 & 0 \\ 0 & 20\end{bmatrix}$, $d_k = 2$:
1. $Q K^\top = \begin{bmatrix}1 & 1 \\ 0 & 1\end{bmatrix}$, scaled by $\frac{1}{\sqrt{2}} \approx 0.707$: $\begin{bmatrix}0.707 & 0.707 \\ 0 & 0.707\end{bmatrix}$.
2. **Row 1 softmax:** $[0.5, 0.5] \implies \text{out}_1 = 0.5[10, 0] + 0.5[0, 20] = \mathbf{[5, 10]}$.
3. **Causal mask on Row 1** (token 1 cannot see token 2): Row 1 becomes $[0.707, -\infty] \implies \text{softmax} = [1.0, 0.0] \implies \text{out}_1 = \mathbf{[10, 0]}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `scaled_dot_product_attention()`: numerically stable `softmax(Q @ K^T / sqrt(d_k) + mask) @ V`.
- `causal_mask(T)`: upper-triangular `-\infty` mask so token $i$ only attends to $j \le i$.
- `multi_head_attention_scratch()`: reshapes `(B, T, D) -> (B, H, T, d_k)`, runs SDPA, and concatenates back.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- `torch_sdpa()` calls `torch.nn.functional.scaled_dot_product_attention` to verify Track A == Track B to `1e-6`.
- Generates [assets/attention_heatmap.png](assets/attention_heatmap.png) comparing **Bidirectional** vs **Causal** attention weight matrices on a sample token sequence.

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Remove `1 / sqrt(d_k)` Scaling at `d_k = 512`:** *Predict:* What happens to the entropy of `softmax` weights and the gradient norm?
2. **Forget the Causal Mask in Autoregressive Training:** *Predict:* Why does training loss drop to ~0 immediately while generation fails completely? (The model cheats by reading token $t+1$!)
3. **O(T²) Memory Wall:** Compute `T × T` attention for `T = 100,000` in fp32. *Predict:* How many GB is one attention matrix? (Motivating **FlashAttention**!)

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Variance Proof for $\sqrt{d_k}$ Scaling:** If $q_i, k_i \sim \mathcal{N}(0, 1)$ i.i.d., then $q \cdot k = \sum_{i=1}^{d_k} q_i k_i$ has mean $0$ and variance $\mathbf{d_k}$. Dividing by $\sqrt{d_k}$ restores unit variance $\text{Var} = 1$.
- **Scaled Dot-Product Attention:**
  $$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^\top}{\sqrt{d_k}} + M\right) V$$
- **FlashAttention Insight:** Standard attention materializes the $O(T^2)$ matrix in GPU HBM; FlashAttention tiles $Q, K, V$ in fast SRAM using online softmax, cutting HBM traffic without changing the math!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain Query, Key, and Value like searching for answers in a library where every book shouts how relevant it is.
2. **Interview version:** *"Why do we scale dot-product attention by $1/\sqrt{d_k}$, and how does FlashAttention reduce memory from $O(T^2)$ to $O(T)$ without approximation?"*

---

## 9. 🏆 Boss Fight: Multi-Head Causal Attention

See [boss-fight/README.md](boss-fight/README.md) (implement a PyTorch `MultiHeadCausalAttention` module matching `F.scaled_dot_product_attention`).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
