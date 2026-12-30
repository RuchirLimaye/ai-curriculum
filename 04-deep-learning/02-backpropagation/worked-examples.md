# 02 - Backpropagation — Worked Examples

## Softmax + Cross-Entropy Gradient
For `logits=[1.2, -0.5, 0.3]`, `target=1`: softmax probabilities are $p \approx [0.635, 0.116, 0.249]$. Loss $= -\ln(0.116) \approx 2.154$, gradient $= p - [0,1,0] = [0.635, -0.884, 0.249]$.
