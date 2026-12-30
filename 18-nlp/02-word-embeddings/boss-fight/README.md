# Boss Fight: The Vector Analogy Solver

**Goal:** Implement `find_nearest_analogy(a, b, c, embeddings)` in [starter.py](starter.py) using cosine similarity on `b - a + c` (excluding `a`, `b`, `c`).

## PACE Plan
1. **Plan:** Compute `target = embeddings[b] - embeddings[a] + embeddings[c]`.
2. **Analyze:** Normalize vectors to measure angle (cosine similarity), not magnitude.
3. **Construct:** Complete `find_nearest_analogy` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Correct analogy prediction on test vectors (20 XP)
- Excludes query words `{a, b, c}` from candidates (10 XP)
- Handles zero-norm edge case safely (10 XP)
