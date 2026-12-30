# Quest 03: Meaning in Context (Contextual Embeddings & Arcade A9)

> **Chapter:** Natural Language Processing · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `18-nlp/02-word-embeddings`  
> **Sources:** Own notes (`Learnings/03_NLP` §5, §7).

---

## 1. 🎯 The Hook: Why "Bank" Needs Two Different Vectors

Compare two sentences:
1. `"I sat by the river bank watching the water."`
2. `"I deposited money at the bank yesterday."`

Static Word2Vec gives `"bank"` the **exact same vector** in both sentences! Contextual embeddings (ELMo, BERT, and modern sentence encoders) compute a **new vector for every token conditioned on its neighbors** using self-attention. And when we pool those token vectors into a sentence vector, we unlock **semantic search** over your own notes (**Arcade A9**)!

---

## 2. 🧸 Toy World: Self-Attention Mixing + Notes Search (Arcade A9)

```mermaid
flowchart LR
    T["Tokens: river, bank, water"] --> QKV["Self-Attention mixes neighbors"]
    QKV --> C["Contextualized 'bank' (water-flavored)"]
    C --> Pool["Mean Pool -> Note Vector"]
    Pool --> Search["Cosine Search (Arcade A9)"]
```

- Each token sends a **Query** to every other token's **Key**, and blends their **Values** by attention weight.
- Mean-pooling the contextualized tokens produces a sentence/note embedding so `"deposit cash"` matches `"bank account"` even with zero overlapping words!

---

## 3. ✋ Unplugged: 1 Contextual Mixing Step by Hand

Suppose `"bank"` has static value $v_{\text{bank}} = [1, 0]$, `"river"` has $v_{\text{river}} = [0, 1]$, and `"money"` has $v_{\text{money}} = [0, -1]$.
- In `"river bank"`, if attention puts weight $0.5$ on `"river"` and $0.5$ on `"bank"`:
  $$h_{\text{bank}} = 0.5[0, 1] + 0.5[1, 0] = \mathbf{[0.5, +0.5]}$$
- In `"money bank"`, attention puts weight $0.5$ on `"money"` and $0.5$ on `"bank"`:
  $$h_{\text{bank}} = 0.5[0, -1] + 0.5[1, 0] = \mathbf{[0.5, -0.5]}$$
Same word `"bank"`, two different vectors!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `self_attention_contextualize(X, W_q, W_k, W_v)` implements scaled dot-product self-attention in 12 lines of NumPy.
- `encode_note_contextual(tokens, static_embs, W_q, W_k, W_v)` produces a contextualized note vector via attention + mean pooling.
- `search_notes(query, notes, encode_fn, top_k)` ranks notes by cosine similarity (**Arcade A9** core engine).

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Uses PyTorch `nn.MultiheadAttention` + mean pooling on a mini personal knowledge base of 8 notes.
- Computes the pairwise query-vs-note cosine similarity matrix and saves [assets/contextual_similarity.png](assets/contextual_similarity.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Zero Out Attention Off-Diagonals:** Force attention matrix to be the identity $I$. *Predict:* What happens to `"river bank"` vs `"money bank"`? (They collapse back to static embeddings!)
2. **Forget $\sqrt{d_k}$ Scaling:** Multiply $Q K^\top$ by 100 without dividing by $\sqrt{d_k}$. *Predict:* What happens to the softmax weights? (Spikes to one-hot, killing gradients.)
3. **Max Pooling vs Mean Pooling:** Pool by taking `max` over all tokens in a long note. *Predict:* Why can one outlier word dominate the whole note vector?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Scaled Dot-Product Attention:**
  $$\text{Attn}(Q, K, V) = \text{softmax}\left(\frac{Q K^\top}{\sqrt{d_k}}\right) V$$
- **Why $\sqrt{d_k}$:** If $q, k \sim \mathcal{N}(0, I_{d_k})$, then $\text{Var}(q^\top k) = d_k$. Dividing by $\sqrt{d_k}$ restores unit variance so softmax stays out of saturation.
- **Cosine Similarity Search:** $\text{sim}(q, d) = \frac{e(q)^\top e(d)}{\|e(q)\|_2 \|e(d)\|_2}$. Pre-normalizing note embeddings turns retrieval into a single matrix-vector product $E_{\text{notes}} \hat{q}$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain how `"bank"` knows whether it means a river or a money vault by looking at its neighbors.
2. **Interview version:** *"Why do contextual embeddings outperform static Word2Vec for semantic search, and why do we scale dot-product attention by $\sqrt{d_k}$?"*

---

## 9. 🏆 Boss Fight: Arcade A9 — Semantic Notes Search Engine

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
