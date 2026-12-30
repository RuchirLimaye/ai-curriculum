# 03 - Optimization & Training — Notes

## 1. Problem Statement
Prevent vanishing/exploding activations and stabilize deep network training.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Variance explodes or vanishes across depth unless weights are scaled (Xavier/He) and activations are normalized (LayerNorm/RMSNorm).

## 4. Formal Definition
He init: $\operatorname{Var}(W) = \frac{2}{n_{\text{in}}}$. LayerNorm: $\hat{x} = \frac{x - \mu}{\sqrt{\sigma^2 + \epsilon}} \odot \gamma + \beta$. RMSNorm: $\hat{x} = \frac{x}{\operatorname{RMS}(x) + \epsilon} \odot \gamma$.

## 5. Mathematical Derivation
For ReLU ($\mathbb{E}[\text{ReLU}(z)^2] = \frac{1}{2}\operatorname{Var}(z)$), preserving forward variance $\operatorname{Var}(y) = n_{\text{in}} \operatorname{Var}(w) \frac{1}{2} \operatorname{Var}(x) = \operatorname{Var}(x)$ requires $\operatorname{Var}(w) = 2 / n_{\text{in}}$.

### Detailed Mechanics
1. **BatchNorm vs. LayerNorm vs. RMSNorm:** BatchNorm normalizes across the batch (bad for variable-length sequences or batch=1). LayerNorm normalizes across features per token. RMSNorm drops mean-centering, saving compute with identical Transformer quality (used in Llama/Qwen).

## 6. Worked Examples
For $n_{\text{in}} = 512$, He std $= \sqrt{2/512} = 0.0625$.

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
