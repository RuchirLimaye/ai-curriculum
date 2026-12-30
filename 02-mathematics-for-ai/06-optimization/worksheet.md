# 06 - Optimization — Worksheet

## Part A: Concepts
1. Why is AdamW preferred over Adam when training Transformers?
2. Why do we use linear learning-rate warmup at the start of Transformer training?
3. What happens to GD on $f(x) = \frac{1}{2} L x^2$ if $\eta > 2/L$?

## Part B: Hand Calculations
1. Compute 2 steps of GD on $f(x) = 2x^2$ starting at $x_0 = 4$ with $\eta = 0.25$.
2. Compute `cosine_lr(step=5, total_steps=10, max_lr=0.1, min_lr=0.0, warmup_steps=0)`.
