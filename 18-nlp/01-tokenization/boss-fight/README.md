# Boss Fight: The Subword Tokenizer

**Goal:** Implement `build_and_encode(corpus, query, num_merges)` in [starter.py](starter.py) so it learns BPE merges from `corpus`, encodes `query` with fertility ≤ 2.5 tokens/word, and decodes back to `query` exactly.

## PACE Plan
1. **Plan:** Reuse character + `</w>` splitting and iterative pair merging.
2. **Analyze:** Frequent pairs compress common stems first.
3. **Construct:** Complete `build_and_encode` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Round-trip decode matches `query` exactly (20 XP)
- Fertility ≤ 2.5 on test query (10 XP)
- Handles unseen compound words without `<UNK>` (10 XP)
