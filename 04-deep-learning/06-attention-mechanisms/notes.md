# 06 - Attention Mechanisms — Notes

## 1. Problem Statement
Allow every token to directly attend to relevant tokens in $O(1)$ path length without recurrent bottlenecks.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Queries ask "what am I looking for?", Keys advertise "what do I contain?", and Values carry "what do I output?". Dividing by $\sqrt{d_k}$ keeps dot-product variance at $1$ so softmax does not saturate.

## 4. Formal Definition
$\operatorname{Attention}(Q, K, V) = \operatorname{softmax}\left(\frac{Q K^\top}{\sqrt{d_k}} + M\right) V$.

## 5. Mathematical Derivation
If $q_i, k_i \sim \mathcal{N}(0, 1)$ i.i.d., $\operatorname{Var}(q \cdot k) = \sum_{i=1}^{d_k} \operatorname{Var}(q_i k_i) = d_k$. Scaling by $1/\sqrt{d_k}$ restores unit variance.

### Detailed Mechanics
1. **Why Multi-Head Attention (MHA)?** Single-head attention averages all relationships into one weight matrix. Splitting $d_{\text{model}}$ into $h$ heads of size $d_k = d_{\text{model}}/h$ lets different heads track syntax, coreference, and position simultaneously.
2. **Causal Masking:** Setting upper-triangular scores ($j > i$) to $-\infty$ before softmax ensures token $i$ cannot cheat by reading future tokens $j > i$.

## 6. Worked Examples
For $Q=K=[[1,0],[0,1]]$, $V=[[10,0],[0,20]]$, $d_k=2$, causal mask prevents token 0 from seeing token 1.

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
