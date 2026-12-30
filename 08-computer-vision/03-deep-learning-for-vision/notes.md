# 03 - Deep Learning for Vision — Notes

## 1. Problem Statement
Design multi-scale vision backbones (ResNet, FPN, ViT) with appropriate receptive fields.

## 2. Prerequisites
[04-deep-learning/04-cnn-architectures](../../04-deep-learning/04-cnn-architectures/README.md)

## 3. Intuitive Explanation
Early CNN layers capture edges; deeper layers capture semantics at lower spatial resolution. Feature Pyramid Networks (FPN) fuse high-resolution shallow maps with semantically rich deep maps to detect both small and large objects.

## 4. Formal Definition
- **Receptive field recurrence:** $r_l = r_{l-1} + (k_l - 1) \prod_{i=1}^{l-1} s_i$.

## 5. Mathematical Derivation
Two $3\times 3$ stride-1 convs have $r_1 = 3$, $r_2 = 3 + (3-1)\cdot 1 = 5$ (same receptive field as $5\times 5$, with $18$ vs $25$ weights).

### Detailed Mechanics
1. **Effective Receptive Field:** Theoretical receptive field grows linearly with depth and multiplicatively with stride, but central pixels contribute exponentially more (Gaussian-like effective receptive field).
2. **FPN Top-Down Pathway:** Upsamples coarse semantic maps and adds $1\times 1$-projected shallow maps so every scale has strong semantics.

## 6. Worked Examples
Three $3\times 3$ stride-1 layers give receptive field $7\times 7$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Backbone selection (ConvNeXt vs ViT vs ResNet), FPN for small-object detection, transfer learning with differential learning rates.

## 9. Limitations & Failure Modes
Effective receptive field is much smaller than theoretical receptive field (Gaussian decay toward center).

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
He et al. (2016), *Deep Residual Learning*; Lin et al. (2017), *Feature Pyramid Networks*.
