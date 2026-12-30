# 03 - Optimization & Training — Cheatsheet

- **He Init (ReLU):** $\sigma = \sqrt{2/n_{\text{in}}}$ | **Xavier (Tanh):** $\sigma = \sqrt{1/n_{\text{in}}}$
- **RMSNorm:** $x / \sqrt{\text{mean}(x^2)+\epsilon}$ (faster than LayerNorm, used in modern LLMs)
