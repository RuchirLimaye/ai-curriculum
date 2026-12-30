# 01 - Neural Network Fundamentals — Notes

## 1. Problem Statement
Compose affine transformations and non-linear activations to learn hierarchical representations.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Without non-linear activations, a 100-layer MLP collapses to a single linear map $W_L \cdots W_1 x$. Activations (ReLU, GELU, SiLU) bend space so MLPs can approximate any continuous function on compact sets.

## 4. Formal Definition
MLP layer: $h^{(l)} = \phi(W^{(l)} h^{(l-1)} + b^{(l)})$. ReLU: $\max(0, z)$. GELU: $z \Phi(z)$.

## 5. Mathematical Derivation
Two-layer linear composition: $W_2(W_1 x + b_1) + b_2 = (W_2 W_1)x + (W_2 b_1 + b_2) = W_{\text{eff}} x + b_{\text{eff}}$.

### Detailed Mechanics
1. **Why Non-Linearity Matters:** Any composition of linear layers $W_L \cdots W_1 x$ is a single linear map. ReLU/GELU/SiLU create piecewise-linear or smooth non-linear decision boundaries.
2. **Modern Activations:** ReLU ($\max(0,z)$) is fast but can suffer "dead ReLUs" for $z < 0$. GELU and SiLU/Swish ($z\sigma(z)$) are smooth and standard in Transformers.

## 6. Worked Examples
XOR cannot be solved by 1 linear layer, but a 2-unit ReLU hidden layer separates $(0,1),(1,0)$ from $(0,0),(1,1)$.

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
