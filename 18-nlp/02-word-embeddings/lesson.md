# Quest 02: Words as Points in Space (Word Embeddings)

> **Chapter:** Natural Language Processing · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `18-nlp/01-tokenization`, `02-mathematics-for-ai`  
> **Sources:** Own notes (`Learnings/03_NLP` §1.3, §4).

---

## 1. 🎯 The Hook: Why Is "Cat" Perpendicular to "Dog" in One-Hot Space?

In one-hot encoding, `"cat"` = `[1, 0, 0]` and `"dog"` = `[0, 1, 0]`. Their dot product is **0**! To a one-hot vector, `"cat"` is just as unrelated to `"dog"` as it is to `"refrigerator"`.

J.R. Firth's famous 1957 clue changed NLP forever:
> *"You shall know a word by the company it keeps."*

If `"cat"` and `"dog"` both appear near `"pet"`, `"food"`, and `"vet"`, then training a small vector to **predict neighboring words** automatically places `"cat"` and `"dog"` right next to each other in geometry—and even makes vector arithmetic like `king - man + woman ≈ queen` emerge!

---

## 2. 🧸 Toy World: The Neighborhood Predictor (Skip-Gram)

```mermaid
flowchart LR
    C["Center word: king"] --> E["Embedding Lookup v_king"]
    E --> D["Dot product with context words"]
    D --> P["Push up: crown, royal<br/>Push down: banana, car"]
```

- **Co-occurrence + SVD:** Count how often words appear in a window, take Positive Pointwise Mutual Information (PPMI), and compress with SVD.
- **Skip-gram + Negative Sampling (SGNS):** Instead of computing a giant softmax over 50,000 words, update the true `(center, context)` pair upward and $k$ random "noise" words downward.

---

## 3. ✋ Unplugged: 1 Skip-Gram Negative Sampling Step by Hand

Suppose `v_king = [1.0, 0.0]`, positive context `u_crown = [0.0, 1.0]`, negative word `u_car = [1.0, 0.0]`, and learning rate $\eta = 0.5$:
1. Positive score: $v_{\text{king}} \cdot u_{\text{crown}} = 0 \implies \sigma(0) = 0.5$. Error $= (1 - 0.5) = +0.5$.
2. Negative score: $v_{\text{king}} \cdot u_{\text{car}} = 1 \implies \sigma(1) \approx 0.73$. Error $= (0 - 0.73) = -0.73$.
3. `v_king` moves toward `u_crown` (`+0.5 * u_crown`) and away from `u_car` (`-0.73 * u_car`)!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `build_cooccurrence_embeddings(corpus, window, dim)` computes PPMI + truncated SVD embeddings.
- `train_skipgram_ns(corpus, dim, epochs)` trains Skip-gram with Negative Sampling from scratch in NumPy.
- `cosine_similarity` and `solve_analogy(a, b, c, emb)` compute `b - a + c` analogies.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch `nn.Embedding` Skip-gram model on a structured royalty/animal/tech corpus.
- Projects embeddings to 2D with PCA and saves [assets/word_space.png](assets/word_space.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Window Size = 0:** Set `window=0` in `build_cooccurrence_embeddings`. *Predict:* Why does the co-occurrence matrix become empty?
2. **Zero Negative Samples:** Remove negative updates in `train_skipgram_ns`. *Predict:* What trivial solution do all vectors collapse to? (All identical!)
3. **Tiny Corpus:** Train on 2 sentences. *Predict:* Why do analogies fail even if training loss hits 0?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Skip-gram Softmax Bottleneck:** $P(w_o \mid w_c) = \frac{\exp(u_{w_o}^\top v_{w_c})}{\sum_{w=1}^{|V|} \exp(u_w^\top v_{w_c})}$ costs $O(|V|)$ per step.
- **Negative Sampling Objective (SGNS):**
  $$\mathcal{L}_{\text{SGNS}} = -\log \sigma(u_{w_o}^\top v_{w_c}) - \sum_{i=1}^{k} \mathbb{E}_{w_i \sim P_n(w)} \left[ \log \sigma(-u_{w_i}^\top v_{w_c}) \right]$$
  where $P_n(w) \propto f(w)^{3/4}$ smooths rare vs. frequent words.
- **Levy & Goldberg (2014) Equivalence:** SGNS implicitly factorizes the shifted PPMI matrix: $u_o^\top v_c \approx \text{PMI}(o, c) - \log k$.

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain how a computer figures out that `"cat"` and `"dog"` are similar without reading a dictionary.
2. **Interview version:** *"Why does Word2Vec use Negative Sampling instead of full Softmax, and how does Skip-gram relate to matrix factorization of PPMI?"*

---

## 9. 🏆 Boss Fight: The Vector Analogy Solver

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
