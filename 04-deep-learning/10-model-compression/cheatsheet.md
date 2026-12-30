# 10 - Model Compression & Optimization — Cheatsheet

- **Distillation Loss:** $L = (1-\alpha)L_{\text{CE}}(y, p_s) + \alpha T^2 D_{\text{KL}}(\sigma(z_t/T) \| \sigma(z_s/T))$.
- **Magnitude Pruning:** Zero out weights with $|w| < \tau$.
