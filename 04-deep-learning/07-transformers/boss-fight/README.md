# Boss Fight: Arcade A5 — Tiny Shakespeare GPT

**Goal:** Train a PyTorch character-level GPT model on `TINY_SHAKESPEARE_SAMPLE` (from `src/real_tool.py`) so that training cross-entropy loss drops **below 1.0** and `generate()` produces new tokens of the requested length.

## PACE Plan
1. **Plan:** Build a character vocabulary (`stoi`/`itos`) and sample `(block_size,)` context/target pairs.
2. **Analyze:** Ensure causal masking prevents future-token leakage.
3. **Construct:** Implement `train_tiny_gpt` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Final training loss < 1.0 (20 XP)
- Generates valid character string of requested length (10 XP)
- Journal reflection on Pre-LN + KV-cache inference speedup (10 XP)
