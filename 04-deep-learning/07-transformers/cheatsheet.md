# 07 - Transformers — Cheatsheet

- **Block:** $x \leftarrow x + \text{MHA}(\text{Norm}(x))$; $x \leftarrow x + \text{FFN}(\text{Norm}(x))$
- **Params/block:** $\approx 12 d_{\text{model}}^2$ (standard) or $4d^2 + 3 d\cdot d_{\text{ff}}$ (SwiGLU)
