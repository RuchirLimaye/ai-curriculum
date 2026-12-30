# 04 - Recommender Systems (Optional Specialization) — Notes

## 1. Problem Statement
Retrieve and rank personalized items at millisecond scale while handling cold-start users/items.

## 2. Prerequisites
[07-rag/01-information-retrieval](../../07-rag/01-information-retrieval/README.md), [02-mathematics-for-ai/01-linear-algebra](../../02-mathematics-for-ai/01-linear-algebra/README.md)

## 3. Intuitive Explanation
Production recommenders use two stages: Two-Tower candidate retrieval (dot product in ANN index, $O(\log N)$) followed by heavy multi-task ranking (CTR/CVR) evaluated with `nDCG@k` (see `07-rag/01-information-retrieval`).

## 4. Formal Definition
- **Matrix Factorization:** $\hat{r}_{ui} = \mu + b_u + b_i + p_u^\top q_i$.

## 5. Mathematical Derivation
Two-tower models encode user and item independently so item embeddings can be pre-indexed in HNSW.

## 6. Worked Examples
User vector `[0.8, 0.6]` scores item A `[1.0, 0.0]` at `0.8` vs item B `[0.0, 1.0]` at `0.6`.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
E-commerce recommendations, feed ranking, semantic item matching.

## 9. Limitations & Failure Modes
Popularity bias and feedback loops starve new cold-start items without exploration/content features.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Covington et al. (2016), *Deep Neural Networks for YouTube Recommendations*.
