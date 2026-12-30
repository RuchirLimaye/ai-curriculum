# Quest 06: LLM Evaluation — ROUGE, BLEU, Benchmarks, Kappa & Debiased Judges

> **Chapter:** GenAI & LLMs · **XP:** 100 · **Time:** ~3 hours  
> **Prerequisites:** `06-genai-llm/02-llm-apis-and-prompting`  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md` (Week 2: ROUGE, BLEU, Benchmarks), [notes.md](notes.md).

---

## 1. 🎯 The Hook: "It Looks Good to Me" Is Not an Evaluation Pipeline

Changing a single sentence in a system prompt—or quantizing a model from BF16 to INT8—can silently break 15% of edge cases. Without an automated, calibrated eval harness combining **overlap metrics**, **standardized benchmarks**, **inter-rater agreement ($\kappa$)**, and **position-debiased LLM-as-a-Judge**, every release is guesswork.

---

## 2. 📏 Lexical Overlap Metrics: ROUGE vs. BLEU

```mermaid
flowchart LR
    Ref["Reference Text"] --> ROUGE["ROUGE (Recall-Oriented)<br/>Summarization"]
    Ref --> BLEU["BLEU (Precision-Oriented + BP)<br/>Translation"]
    Pred["Model Output"] --> ROUGE
    Pred --> BLEU
```

### ROUGE (Recall-Oriented Understudy for Gisting Evaluation)
Built for **summarization**, where capturing key reference facts matters most:
- **ROUGE-1 / ROUGE-2:** Unigram / bigram overlap recall, precision, and F1 against the human reference.
- **ROUGE-L:** Uses **Longest Common Subsequence (LCS)**—rewards preserving word order without requiring strict contiguity.

### BLEU (Bilingual Evaluation Understudy)
Built for **machine translation**, where fluency and exactness matter:
- Computes **clipped $n$-gram precision** (each $n$-gram in the prediction can match at most as many times as it appears in the reference, stopping `"the the the"` from scoring 1.0).
- Multiplies by a **Brevity Penalty ($BP$)** so ultra-short outputs cannot game precision:
  $$BP = \min\!\left(1,\; \exp\!\left(1 - \frac{r}{c}\right)\right)$$
  where $r$ is reference length and $c$ is candidate length.

### Why $n$-Gram Metrics Are Never Enough
ROUGE and BLEU penalize valid paraphrases (*"car"* vs. *"automobile"*) and are completely blind to **factual hallucinations** (changing *"did"* to *"did not"* barely dents ROUGE-1!).

---

## 3. 🏆 Benchmarks, Cohen's Kappa & LLM-as-a-Judge

1. **Standardized Benchmarks:**
   - **MMLU:** 57-subject multiple-choice exam (math, law, CS, medicine).
   - **GSM8K:** Grade-school multi-step math word problems.
   - **HELM / BIG-bench:** Holistic evaluation across accuracy, calibration, robustness, fairness, and toxicity.
   - *Watch out for benchmark contamination:* Public test sets often leak into web pretraining corpora—always maintain a **private, domain-specific golden eval set**.
2. **Cohen's Kappa ($\kappa$) for Human / Judge Calibration:**
   Raw percent agreement is misleading on imbalanced classes (95% positive $\implies$ two coin-flippers agree ~90% by chance!). Cohen's $\kappa$ corrects for chance agreement:
   $$\kappa = \frac{p_o - p_e}{1 - p_e}$$
   where $p_o$ is observed agreement and $p_e$ is expected agreement under independence ($\kappa > 0.8$ = strong).
3. **Position-Debiased Pairwise LLM-as-a-Judge:**
   LLM judges exhibit **position bias** (favoring whichever answer appears in Slot A) and **verbosity bias**. To eliminate position bias:
   - Run the judge twice: `(A, B)` and `(B, A)`.
   - Count a win **only** when the same candidate wins in **both** orders; if the preference flips, record `"tie"`.

---

## 4. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `rouge_1_f1(pred, ref)` and `rouge_l_f1(pred, ref)`: Unigram and LCS-based F1 scores.
- `bleu_1(pred, ref)`: Clipped unigram BLEU with brevity penalty.
- `cohens_kappa(rater_a, rater_b)`: Chance-corrected inter-annotator agreement.
- `debiased_pairwise_judge(ab_winner, ba_winner)`: Resolves `(A, B)` vs `(B, A)` swaps to eliminate position bias.

---

## 5. 💥 Break It!

1. **Gaming Unclipped Precision:** Predict `"the the the the"` against `"the cat sat on the mat"`. Why does unclipped precision hit `1.0` while clipped BLEU caps it at `2/4 = 0.5`?
2. **Short-Output Gaming:** Predict just `"the"` ($c=1$) against a 10-word reference ($r=10$). What does $BP = e^{1 - 10} = e^{-9}$ do to the BLEU score?
3. **Hallucination Blind Spot:** Reference: `"Patient has no history of diabetes."` Prediction: `"Patient has history of diabetes."` Why does ROUGE-1 stay near `0.9` even though the clinical meaning inverted?
