# Quest 11: Model Optimization (ONNX, Operator Fusion, INT8 Quantization & TensorRT)

> **Chapter:** Computer Vision · **XP:** 130 · **Time:** ~4 hours  
> **Prerequisites:** `08-computer-vision/04-object-detection`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` Part 4 §7.4 (Optimization Techniques), [notes.md](notes.md).

---

## 1. 🎯 The Hook: Getting a 4× Speedup Without Changing a Single Line of Model Architecture

PyTorch eager mode launches hundreds of tiny CUDA kernels with Python dispatch overhead and writes intermediate tensors to GPU HBM between every layer. Exporting to **ONNX** and compiling with **TensorRT** fuses `Conv + BatchNorm + ReLU` into a single kernel and shrinks weights/activations from **FP32 (4 B)** to **FP16 (2 B)** or **INT8 (1 B)**—unlocking 2×–4× higher FPS on the exact same GPU.

---

## 2. 📐 Quantization & Throughput Math

### Precision & Memory Bandwidth
| Precision | Bytes / Element | Weight Bandwidth Reduction | Typical Accuracy Impact |
|---|---|---|---|
| **FP32** | 4 B | $1\times$ (baseline) | Baseline |
| **FP16** | 2 B | $2\times$ | Negligible (safe default) |
| **INT8** | 1 B | $4\times$ | Requires representative calibration |

### Symmetric INT8 Quantization
Given float tensor $x$, scale $s = \frac{\max(|x|)}{127}$:
$$q = \operatorname{clamp}\!\left(\operatorname{round}\!\left(\frac{x}{s}\right),\, -128,\, 127\right), \qquad \hat{x} = q \cdot s$$
Maximum rounding error per element is $\le s / 2$ (unless clipped).

### Throughput & Stream Capacity
$$\text{Total FPS} = \frac{\text{batch\_size} \times 1000}{\text{batch\_latency\_ms}}, \qquad \text{FPS per Stream} = \frac{\text{Total FPS}}{N_{\text{streams}}}$$

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `quantize_int8_symmetric(tensor)`: Computes optimal scale $s = \max(|x|)/127$ and quantizes to `np.int8` (handling all-zero tensors safely).
- `dequantize_int8_symmetric(q_tensor, scale)`: Reconstructs `float32` values.
- `throughput_calculator(latency_ms, batch_size=1, num_streams=1)`: Computes total FPS, per-stream FPS, per-frame latency, and 30-FPS headroom.

---

## 4. 💥 Break It!

1. **Calibrate INT8 Using Random Gaussian Noise Instead of Real Images:** Why do activation dynamic ranges mismatch production frames and wreck bounding-box regression?
2. **Quantize an All-Zero Tensor Without Guarding `max_abs == 0`:** Division by zero produces `NaN` scales!
3. **Increase `batch_size` to `64` for a Single Live Camera:** Total FPS looks huge, but batching 64 frames adds >2 seconds of latency—why must real-time streams bound batch size?
