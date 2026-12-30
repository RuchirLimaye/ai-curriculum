# Boss Fight: Multi-Head Causal Attention Layer

**Goal:** Implement a PyTorch `CausalSelfAttention(nn.Module)` using `F.scaled_dot_product_attention(..., is_causal=True)` that preserves `(B, T, D)` shape and enforces strict causality (future token perturbations must not affect earlier outputs).

## PACE Plan
1. **Plan:** Project `x` into `Q, K, V` with `nn.Linear(D, 3 * D)`.
2. **Analyze:** Reshape to `(B, num_heads, T, head_dim)` before calling `F.scaled_dot_product_attention`.
3. **Construct:** Implement `CausalSelfAttention` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Correct `(B, T, D)` output shape (15 XP)
- Strict causality verified by perturbation test (15 XP)
- Journal reflection on why $1/\sqrt{d_k}$ scaling prevents softmax saturation (10 XP)
