# 11 - Model Optimization (ONNX & TensorRT) — Notes

## 1. Problem Statement
Accelerate vision inference latency and throughput via graph export (ONNX), FP16/INT8 quantization, and TensorRT.

## 2. Prerequisites
[04-object-detection](../04-object-detection/README.md)

## 3. Intuitive Explanation
PyTorch eager execution has Python dispatch overhead. Exporting to ONNX and compiling with TensorRT fuses operators (Conv+BN+ReLU), selects optimal CUDA kernels, and halves memory bandwidth via FP16/INT8.

## 4. Formal Definition
- **Symmetric INT8 quantization:** $q = \operatorname{clamp}(\operatorname{round}(x / s), -128, 127)$ where $s = \max(|x|) / 127$.

## 5. Mathematical Derivation
FP32 ($4\text{ B}$) $\to$ FP16 ($2\text{ B}$) $\to$ INT8 ($1\text{ B}$) cuts weight bandwidth by $2\times$ and $4\times$.

### Detailed Mechanics
1. **Operator Fusion:** TensorRT fuses `Conv2d + BatchNorm + ReLU` into one CUDA kernel, eliminating intermediate HBM reads/writes.
2. **INT8 Calibration:** Uses a representative calibration dataset (100–500 images) to measure activation dynamic ranges (entropy/percentile) before quantizing.

## 6. Worked Examples
With $s = 12.7 / 127 = 0.1$, $x = 3.45 \implies q = 35 \implies \hat{x} = 3.5$ (quantization error $0.05$).

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Exporting YOLO/ResNet to ONNX, TensorRT `trtexec` FP16/INT8 calibration, dynamic batching.

## 9. Limitations & Failure Modes
INT8 without representative calibration data can severely degrade bounding-box regression accuracy.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
NVIDIA TensorRT Developer Guide; ONNX Runtime Performance Tuning.
