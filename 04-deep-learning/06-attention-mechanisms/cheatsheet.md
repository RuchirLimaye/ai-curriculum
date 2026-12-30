# 06 - Attention Mechanisms — Cheatsheet

- **Scaled Dot-Product:** $\operatorname{softmax}(QK^\top / \sqrt{d_k} + M)V$
- **Complexity:** $O(T^2 d)$ time and $O(T^2)$ attention-matrix memory
