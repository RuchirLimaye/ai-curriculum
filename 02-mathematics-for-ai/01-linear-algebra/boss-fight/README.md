# Boss Fight: The Eigen-Compressor (SVD Image Compression)

**Goal:** Compress a 2D grayscale matrix $A \in \mathbb{R}^{m \times n}$ to rank $k$ using SVD ($A_k = U_{:,:k} \Sigma_{:k} V^T_{:k,:}$) so that at least **90% of the Frobenius energy** ($\|A_k\|_F^2 / \|A\|_F^2 \ge 0.90$) is preserved with the smallest possible rank $k$.

## PACE Plan
1. **Plan:** Compute SVD once, then inspect how singular values $\sigma_1 \ge \sigma_2 \ge \dots$ decay.
2. **Analyze:** Energy captured by top $k$ singular values is $\sum_{i=1}^k \sigma_i^2 / \sum_i \sigma_i^2$.
3. **Construct:** Complete `reconstruct_rank_k` and `min_rank_for_energy` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` until it passes!

## Rubric (40 XP)
- Correct rank-$k$ SVD reconstruction (20 XP)
- Minimal $k$ achieving $\ge 90\%$ energy (10 XP)
- Short note on why low-rank SVD removes noise (10 XP)
