# 12 - Explainable AI & Model Interpretability — Cheatsheet

- **Shapley Value:** $\phi_i(v) = \sum_{S \subseteq N \setminus \{i\}} \frac{|S|!(|N|-|S|-1)!}{|N|!}[v(S\cup\{i\}) - v(S)]$.
- **Efficiency:** $\sum_{i=1}^d \phi_i = f(x) - \mathbb{E}[f(X)]$.
