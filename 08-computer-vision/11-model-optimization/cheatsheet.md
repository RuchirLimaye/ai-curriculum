# 11 - Model Optimization — Cheatsheet

- **ONNX:** Portable graph IR; verify max abs diff $< 10^{-4}$ vs PyTorch
- **TensorRT:** Kernel fusion + FP16 ($2\times$) / INT8 ($4\times$ with calibration)
