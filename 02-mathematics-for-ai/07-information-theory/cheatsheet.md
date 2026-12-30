# 07 - Information Theory — Cheatsheet

- **Entropy:** $H(p) = -\sum p_i \log p_i$ (max $= \log K$ at uniform)
- **Cross-Entropy:** $H(p, q) = -\sum p_i \log q_i = H(p) + D_{\text{KL}}(p \| q)$
- **Gibbs' Inequality:** $D_{\text{KL}}(p \| q) \ge 0$, $= 0 \iff p = q$
- **Mutual Information:** $I(X; Y) = H(X) - H(X \mid Y) \ge 0$
