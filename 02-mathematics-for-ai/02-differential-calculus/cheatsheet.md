# 02 - Differential Calculus — Cheatsheet

- **Sigmoid:** $\sigma'(z) = \sigma(z)(1 - \sigma(z)) \in (0, 0.25]$
- **Tanh:** $\tanh'(z) = 1 - \tanh^2(z) \in (0, 1]$
- **ReLU:** $\text{ReLU}'(z) = \mathbb{1}[z > 0]$
- **Chain rule:** $\frac{dL}{dx} = \frac{dL}{dy}\frac{dy}{dx}$
- **Central difference:** $\frac{f(x+h) - f(x-h)}{2h}$, error $O(h^2)$, optimal $h \approx 10^{-5}$ in float64
