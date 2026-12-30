# 10 - Model Compression & Optimization — Notes

## 1. Problem Statement
Reduce model memory, energy, and latency via pruning, quantization (PTQ/QAT), knowledge distillation, and low-rank factorization.

## 2. Prerequisites
[08-pytorch-engineering](../08-pytorch-engineering/README.md)

## 3. Intuitive Explanation
Post-Training Quantization (PTQ) quantizes frozen weights; Quantization-Aware Training (QAT) inserts fake-quantize nodes with Straight-Through Estimator (STE) gradients. Knowledge Distillation trains a compact student to match a teacher's soft temperature-scaled logits.

## 4. Formal Definition
- **Distillation Loss:** $L = (1-\alpha)L_{\text{CE}}(y, p_s) + \alpha T^2 D_{\text{KL}}(\sigma(z_t/T) \| \sigma(z_s/T))$.
- **Magnitude Pruning:** Zero out weights with $|w| < \tau$.

## 5. Mathematical Derivation
Multiplying KL loss by $T^2$ keeps gradient magnitudes invariant as temperature $T$ scales logits by $1/T$.

## 6. Worked Examples
Pruning 50% of weights `[0.01, -0.5, 0.02, 0.8]` zeros `[0.01, 0.02]` while keeping `-0.5, 0.8`.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
Mobile/edge deployment, distilling 70B teacher into 8B student, structured 2:4 N:M sparsity on Ampere/Hopper GPUs.

## 9. Limitations & Failure Modes
Unstructured sparsity needs specialized sparse kernels (2:4) to realize wall-clock speedups.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Hinton et al. (2015), *Distilling the Knowledge in a Neural Network*; Han et al. (2015), *Deep Compression*.
