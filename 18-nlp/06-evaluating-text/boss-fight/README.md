# Boss Fight: The Text Evaluation Suite

**Goal:** Implement `evaluate_generation(candidate, reference, token_probs)` in [starter.py](starter.py) returning `{"bleu1": float, "rouge1_f1": float, "perplexity": float}`.

## PACE Plan
1. **Plan:** Reuse clipped unigram precision + brevity penalty for BLEU-1, unigram F1 for ROUGE-1, and `exp(-mean(log p))` for Perplexity.
2. **Analyze:** Guard against empty strings and `p <= 0`.
3. **Construct:** Complete `evaluate_generation` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Accurate clipped BLEU-1 with brevity penalty (15 XP)
- Accurate ROUGE-1 F1 (15 XP)
- Accurate Perplexity calculation (10 XP)
