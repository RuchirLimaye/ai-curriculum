# Boss Fight: Arcade A9 — Semantic Notes Search Engine

**Goal:** Implement `rank_notes(query_vec, note_vecs, notes, top_k)` in [starter.py](starter.py) to return the top-`k` `(index, score, note_text)` tuples sorted by descending cosine similarity.

## PACE Plan
1. **Plan:** Normalize `query_vec` and each row of `note_vecs`.
2. **Analyze:** Matrix-vector product gives all cosine similarities in one shot.
3. **Construct:** Complete `rank_notes` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Top-k ordering matches exact cosine similarity (20 XP)
- Vectorized NumPy implementation (10 XP)
- Safe handling of zero-norm vectors (10 XP)
