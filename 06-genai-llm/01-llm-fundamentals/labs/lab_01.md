# Lab 01 — LLM Fundamentals: BPE Merge Training, Perplexity & Nucleus Sampling

## Objectives
1. Train Byte-Pair Encoding (BPE) merge rules on a toy corpus and inspect merge order.
2. Compute sequence perplexity from token probabilities.
3. Compare `top_p_filter` truncation at `p=0.85` vs `p=1.0`.

## Steps
1. Run `python3 -m unittest discover -s tests`.
2. Run `python3 -m code.experiments` and verify the first BPE merge is `("l", "o")` and `perplexity([0.5, 0.25]) == 2.8284`.
