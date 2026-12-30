# Quest 05: Translate Me (Seq2Seq, Attention & Beam Search)

> **Chapter:** Natural Language Processing · **XP:** 100 · **Time:** ~5 hours  
> **Prerequisites:** `18-nlp/03-contextual-embeddings`  
> **Sources:** Own notes (`Learnings/03_NLP` §7, §8.3, §11).

---

## 1. 🎯 The Hook: Why Can't One Vector Hold a 50-Word Sentence?

Early Seq2Seq models squeezed an entire English sentence into **one fixed-size vector** $h_T$, then asked the decoder to translate from memory. On short 5-word sentences it worked; on 30-word sentences, accuracy collapsed (**the information bottleneck**).

**Attention** (Bahdanau 2015) let the decoder **peek back at every encoder word** at each translation step—and **Beam Search** stopped greedy decoding from getting trapped by a locally tempting first word.

---

## 2. 🧸 Toy World: Encoder-Decoder + Spotlight + Beam Search

```mermaid
flowchart LR
    Src["Source: I love NLP"] --> Enc["Encoder Hidden States h1, h2, h3"]
    Enc --> Attn["Attention Spotlight (weights alpha)"]
    Attn --> Dec["Decoder State s_t -> Target Word"]
    Dec --> Beam["Beam Search (keep top-B hypotheses)"]
```

- **Encoder:** Reads the source sentence and keeps all hidden states $h_1, \dots, h_T$.
- **Attention:** At decoder step $t$, scores each $h_i$ against $s_{t-1}$ to build a dynamic context vector $c_t = \sum_i \alpha_{t,i} h_i$.
- **Beam Search:** Instead of picking only the single highest-probability next word (greedy), keeps the top $B$ partial translations ranked by total log-probability.

---

## 3. ✋ Unplugged: Greedy vs. Beam-2 Search by Hand

Suppose at step 1, `"le"` has prob `0.6` and `"la"` has prob `0.4`.
- After `"le"`, next word `"chat"` has prob `0.2` → total `"le chat"` = $0.6 \times 0.2 = \mathbf{0.12}$.
- After `"la"`, next word `"maison"` has prob `0.8` → total `"la maison"` = $0.4 \times 0.8 = \mathbf{0.32}$.

**Greedy** commits to `"le"` at step 1 and ends up with `0.12`. **Beam-2** keeps both `"le"` and `"la"` alive and discovers `"la maison"` (`0.32`)!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `attention_step(dec_state, enc_states)` computes alignment weights $\alpha$ and context vector $c_t$ in NumPy.
- `beam_search(step_log_probs_fn, start_id, eos_id, beam_width, max_len)` implements log-probability beam search (with length normalization option).

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Trains a PyTorch GRU Encoder-Decoder with dot-product Attention on toy phrase-reordering / translation pairs.
- Visualizes the learned source-target alignment matrix and saves [assets/mt_attention.png](assets/mt_attention.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Beam Width = 1:** Run `beam_search(..., beam_width=1)`. *Predict:* What algorithm is Beam-1 identical to? (Greedy decoding!)
2. **No Length Normalization on Long Beams:** Compare raw sum of log-probs for a 2-word vs. 10-word sequence. *Predict:* Why does raw beam search favor shorter sentences? (Every added token multiplies by $p \le 1$, adding negative log-prob!)
3. **Remove Attention (Last State Only):** Pass only `enc_states[-1]` to the decoder on long reversed sequences. *Predict:* Why does accuracy drop as sequence length grows?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Seq2Seq Conditional Probability:**
  $$P(y_{1:T'} \mid x_{1:T}) = \prod_{t=1}^{T'} P(y_t \mid y_{<t}, c_t), \quad c_t = \sum_{i=1}^{T} \alpha_{t,i} h_i$$
- **Teacher Forcing:** During training, feed the ground-truth $y_{t-1}$ into the decoder at step $t$ instead of $\hat{y}_{t-1}$—fast parallel/stable training, at the cost of **exposure bias** at inference.
- **Length-Normalized Beam Score:**
  $$\text{score}(y_{1:L}) = \frac{1}{L^\alpha} \sum_{t=1}^{L} \log P(y_t \mid y_{<t}, x)$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain how Attention helps a translator read a long sentence without forgetting the beginning.
2. **Interview version:** *"Why did Attention fix the Seq2Seq bottleneck, and why does Beam Search beat greedy decoding (and when can Beam Search still fail)?"*

---

## 9. 🏆 Boss Fight: The Beam Search Decoder

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
