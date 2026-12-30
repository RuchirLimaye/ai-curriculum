# Quest 06: Grading Machine Writing (BLEU, ROUGE-1 & Perplexity)

> **Chapter:** Natural Language Processing · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `18-nlp/05-machine-translation`  
> **Sources:** Own notes (`Learnings/03_NLP` §9).

---

## 1. 🎯 The Hook: Why Would `"the the the the"` Score 100% Without Clipping?

Suppose the reference translation is `"the cat is on the mat"`.
A broken model outputs `"the the the the the the"`.
- Naive unigram precision: every `"the"` appears in the reference → **6/6 = 100%!**
- Meanwhile, a 1-word output `"the"` also gets 100% precision!

To grade machine writing fairly, NLP invented three workhorse metrics:
1. **BLEU** (precision + n-gram clipping + brevity penalty) for Machine Translation.
2. **ROUGE-1** (recall-focused overlap) for Summarization.
3. **Perplexity** ($2^H$ or $\exp(\text{NLL})$) for Language Models.

---

## 2. 🧸 Toy World: Precision vs. Recall vs. Surprise

```mermaid
flowchart LR
    MT["Translation -> BLEU<br/>(Clipped N-gram Precision + Brevity)"]
    SUM["Summary -> ROUGE-1<br/>(Unigram Recall & F1)"]
    LM["Language Model -> Perplexity<br/>(Effective Branching Factor)"]
```

- **BLEU:** *"Did the translation say mostly true things without repeating or cutting short?"*
- **ROUGE-1:** *"Did the summary capture the key words from the reference?"*
- **Perplexity:** *"If the LM is guessing the next word, how many equally likely choices is it confused between?"*

---

## 3. ✋ Unplugged: Clipped Precision & Perplexity by Hand

1. Reference: `"the cat sat"`, Candidate: `"the the the"`.
   - `"the"` appears 3 times in candidate, but only **1** time in reference → clipped count = $\min(3, 1) = 1$.
   - Clipped unigram precision = $1 / 3 = \mathbf{0.333}$ (not `1.0`!).
2. A fair 4-sided die predicts `0.25` for every outcome.
   - Cross-entropy $\text{NLL} = -\ln(0.25) = \ln 4$.
   - Perplexity $= \exp(\ln 4) = \mathbf{4.0}$ ("confused among 4 equally likely choices")!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `clipped_ngram_precision(candidate, reference, n)` prevents `"the the the"` gaming.
- `bleu_score(candidate, reference, max_n=2)` combines geometric mean of clipped precisions with the Brevity Penalty.
- `rouge1_f1(candidate, reference)` computes unigram recall, precision, and F1.
- `perplexity(token_probs)` computes $\exp\left(-\frac{1}{T}\sum \log p_t\right)$.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Evaluates 4 candidate translations (Exact, Paraphrase, Repetition Attack, Truncated) with BLEU, ROUGE-1, and Perplexity.
- Saves a side-by-side comparison bar chart to [assets/eval_metrics.png](assets/eval_metrics.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Zero 2-gram Match:** Candidate shares all 1-grams with reference in shuffled order (`"mat the on is cat the"`). *Predict:* What happens to geometric-mean BLEU if `p_2 = 0` without smoothing? (Collapses to `0.0`!)
2. **Repetition Attack:** Feed `"the the the the"` to `bleu_score`. *Predict:* Why does clipping crush its score?
3. **Zero Probability Token:** Pass `p = 0.0` for one token into `perplexity`. *Predict:* What happens to perplexity? ($\infty$!)

---

## 7. 📐 The Math (MIT-Level Rigor)

- **BLEU:**
  $$\text{BLEU} = \text{BP} \cdot \exp\left(\sum_{n=1}^{N} w_n \log p_n\right), \quad \text{BP} = \begin{cases} 1 & c > r \\ \exp(1 - r/c) & c \le r \end{cases}$$
- **ROUGE-1 Recall / F1:**
  $$R = \frac{\sum_{w} \min(\text{count}_{\text{cand}}(w), \text{count}_{\text{ref}}(w))}{\sum_{w} \text{count}_{\text{ref}}(w)}$$
- **Perplexity (PPL):**
  $$\text{PPL}(x_{1:T}) = \exp\left(-\frac{1}{T}\sum_{t=1}^{T} \log P(x_t \mid x_{<t})\right)$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why `"the the the"` shouldn't get an A+ on a translation test, and what Perplexity measures.
2. **Interview version:** *"Why does BLEU use clipped precision + brevity penalty, why is ROUGE recall-oriented, and what does Perplexity=10 mean intuitively?"*

---

## 9. 🏆 Boss Fight: The Text Evaluation Suite

See [boss-fight/README.md](boss-fight/README.md) (PACE workflow + rubric).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
