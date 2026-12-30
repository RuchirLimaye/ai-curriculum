# 02 - Backpropagation — Cheatsheet

- **Softmax+CE grad:** $\nabla_z L = p - y_{\text{one-hot}}$
- **Grad check:** $|g_{\text{analytic}} - g_{\text{numeric}}| < 10^{-7}$ in float64
