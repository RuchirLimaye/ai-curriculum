# 07 - Transformers — Notes

## 1. Problem Statement
Combine Multi-Head Attention, residual connections, LayerNorm/RMSNorm, and FFNs into scalable sequence architectures.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Pre-LN Transformers apply normalization before attention and FFN ($x + \text{Attn}(\text{LN}(x))$), stabilizing deep training. Sinusoidal/RoPE encodings inject token order.

## 4. Formal Definition
Sinusoidal PE: $\text{PE}_{(pos, 2i)} = \sin(pos / 10000^{2i/d})$, $\text{PE}_{(pos, 2i+1)} = \cos(pos / 10000^{2i/d})$.

## 5. Mathematical Derivation
Parameter count per standard Transformer block: $4 d^2$ (Q,K,V,O projections) + $2 \cdot d \cdot 4d = 8 d^2$ (FFN) $= 12 d^2$.

### Detailed Mechanics
1. **Pre-LN vs. Post-LN:** Post-LN ($\text{LN}(x + \text{Attn}(x))$) requires careful LR warmup to avoid gradient blowup. Pre-LN ($x + \text{Attn}(\text{LN}(x))$) preserves a clean residual highway from input to output.
2. **RoPE (Rotary Position Embeddings):** Rotates $Q$ and $K$ vectors by position-dependent angles so $q_m^\top k_n$ depends only on relative distance $m - n$, extrapolating better than absolute sinusoidal embeddings.

## 6. Worked Examples
For $d=768$, one Transformer block has $\approx 12 \times 768^2 \approx 7.08\text{M}$ parameters.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Used across modern vision backbones, LLMs, and multimodal transformers (implementable directly in PyTorch `nn.Module`).

## 9. Limitations & Failure Modes
Watch for gradient instability, missing `model.eval()`/`torch.no_grad()`, and dtype overflow in FP16.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Goodfellow et al., *Deep Learning*; Vaswani et al. (2017), *Attention Is All You Need*.


---

## Advanced Transformer Blocks: RoPE, GQA & Mixture of Experts (MoE)
- **RoPE (Rotary Position Embeddings):** Rotates $(q_{2i}, q_{2i+1})$ and $(k_{2i}, k_{2i+1})$ by $\theta_i \cdot pos$, so $q_m^\top k_n$ depends purely on relative offset $(m - n)$ and preserves vector norms.
- **GQA (Grouped-Query Attention):** Shares $n_{\text{kv}}$ Key/Value heads across $n_q$ Query heads (e.g., 32 Q-heads sharing 8 KV-heads cuts KV-cache VRAM by $4\times$ with negligible quality loss).
- **Sparse MoE:** Replaces the dense FFN with $E$ expert FFNs and a learned router selecting top-$k$ experts per token ($k=2$ of $8$), decoupling total parameter capacity from per-token FLOPs.
