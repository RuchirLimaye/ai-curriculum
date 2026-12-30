# 04 - CNN Architectures — Notes

## 1. Problem Statement
Exploit translation equivariance and spatial locality in 2D images with convolutions and residual connections.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
A 2D convolution slides a small learnable kernel across an image, sharing weights across space. ResNet skip connections $y = F(x) + x$ create a gradient highway.

## 4. Formal Definition
Output size: $H_{\text{out}} = \lfloor \frac{H + 2P - K}{S} \rfloor + 1$.

## 5. Mathematical Derivation
Backprop through a residual block: $\frac{\partial L}{\partial x} = \frac{\partial L}{\partial y}(1 + \frac{\partial F}{\partial x})$, preventing vanishing gradients.

### Detailed Mechanics
1. **Why 3x3 Stacks Beat 7x7:** Three $3\times 3$ convs have the same $7\times 7$ receptive field with $3(9C^2) = 27C^2$ parameters instead of $49C^2$, plus 3 non-linearities instead of 1.
2. **Residual Connections:** $y = F(x) + x$ guarantees $\frac{\partial y}{\partial x} = I + \frac{\partial F}{\partial x}$, letting gradients flow unimpeded through 100+ layers.

## 6. Worked Examples
$32\times 32$ input with $K=3, P=1, S=1$ gives $H_{\text{out}} = (32+2-3)/1 + 1 = 32$.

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
