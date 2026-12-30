# Quest 06: LLM Evaluation (ROUGE, BLEU, Cohen's Kappa, Position-Debiased Judge)

> **Chapter:** GenAI & LLMs · **XP:** 100 · **Time:** ~3 hours  
> **Prerequisites:** `06-genai-llm/02-llm-apis-and-prompting`  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md` (Week 2: ROUGE, BLEU, Benchmarks), [notes.md](notes.md).

---

## 1. 🎯 The Hook: "It Looks Good to Me" Is Not an Eval

Changing one sentence in a system prompt can silently break 15% of edge cases. Without automated, calibrated evaluation—combining **overlap metrics** (ROUGE/BLEU), **human/judge agreement** (Cohen's $\kappa$), and **position-debiased LLM-as-a-judge**—you are flying blind.

---

## 2. 📏 Evaluation Toolkit

- **ROUGE (Recall-Oriented):** Designed for **summarization**.
  - `ROUGE-1`: unigram recall/F1 against reference.
  - `ROUGE-L`: Longest Common Subsequence (captures word order without strict contiguity).
- **BLEU (Precision-Oriented + Brevity Penalty):** Designed for **translation**. Uses clipped $n$-gram precision with a brevity penalty $BP = \min(1, e^{1 - r/c})$ so short outputs can't game precision.
- **Limitations of $n$-gram metrics:** Penalize valid paraphrases and miss factual hallucinations—hence **benchmarks** (MMLU, GSM8K, HELM) and **LLM-as-a-Judge**.
- **Cohen's Kappa ($\kappa$):** Measures inter-rater agreement beyond chance:
  $$\kappa = \frac{p_o - p_e}{1 - p_e}$$
  where $p_o$ is observed agreement and $p_e$ is expected agreement by chance ($\kappa > 0.8$ = strong).
- **Position-Debiased Pairwise Judge:** LLM judges often favor whichever response appears first (Position A). Run both `(A, B)` and `(B, A)` and count a win only when the preference is **consistent** across both orders; otherwise mark `"tie"`.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `rouge_1_f1(pred, ref)` and `rouge_l_f1(pred, ref)`: Unigram and LCS-based F1 scores.
- `bleu_1(pred, ref)`: Clipped unigram BLEU with brevity penalty.
- `cohens_kappa(rater_a, rater_b)`: Chance-corrected inter-annotator agreement.
- `debiased_pairwise_judge(ab_winner, ba_winner)`: Resolves `(A, B)` vs `(B, A)` swaps to eliminate position bias.

---

## 4. 💥 Break It!

1. **Gaming Unclipped Precision:** Predict `"the the the the"` against `"the cat sat on the mat"`. Why does unclipped precision hit 1.0 while clipped BLEU caps it?
2. **Short-Output Gaming:** Predict just `"the"` against a 10-word reference. Why does the brevity penalty crush BLEU?
3. **Imbalanced Labels:** Two raters agree 90% of the time on a 95%-positive dataset. Why is raw accuracy misleading compared to Cohen's $\kappa$?
