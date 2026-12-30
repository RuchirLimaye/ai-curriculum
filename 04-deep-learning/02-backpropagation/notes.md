# 02 - Backpropagation — Notes

## 1. Problem Statement
Compute exact gradients of scalar losses with respect to millions of parameters in $O(1)$ forward+backward passes.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Reverse-mode autodiff caches forward activations and walks the DAG in reverse topological order, accumulating $\frac{\partial L}{\partial v} = \sum_{u \in \text{users}(v)} \frac{\partial L}{\partial u}\frac{\partial u}{\partial v}$.

## 4. Formal Definition
Softmax + Cross-Entropy gradient w.r.t. logits $z$: $\frac{\partial L}{\partial z} = p - y_{\text{one-hot}}$.

## 5. Mathematical Derivation
Let $L = -\log \frac{e^{z_y}}{\sum_j e^{z_j}} = -z_y + \log\sum_j e^{z_j}$. Differentiating: $\frac{\partial L}{\partial z_k} = -\mathbb{1}[k=y] + \frac{e^{z_k}}{\sum_j e^{z_j}} = p_k - \mathbb{1}[k=y]$.

### Detailed Mechanics
1. **Fused Log-Sum-Exp + Softmax + Cross-Entropy:** Computing `softmax` then `log` separately risks `log(0) = -inf`. Fusing them via Log-Sum-Exp is both numerically exact and gives the clean gradient $p - y_{\text{one-hot}}$.
2. **Gradient Checking:** Always verify custom analytical backward passes against central finite differences ($\text{rel\_err} < 10^{-7}$ in float64).

## 6. Worked Examples
If $p = [0.7, 0.2, 0.1]$ and true class $y=1$, then $\nabla_z L = [0.7, -0.8, 0.1]$.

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
