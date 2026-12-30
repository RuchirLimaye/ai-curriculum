# 12 - Edge AI & DeepStream — Notes

## 1. Problem Statement
Deploy multi-stream RTSP video pipelines on NVIDIA GPUs and Jetson edge devices with zero-copy NVMM memory.

## 2. Prerequisites
[10-video-analytics](../10-video-analytics/README.md), [11-model-optimization](../11-model-optimization/README.md)

## 3. Intuitive Explanation
Copying decoded 1080p frames from GPU to CPU and back kills throughput. DeepStream keeps frames in GPU NVMM memory across `uridecodebin` -> `nvstreammux` -> `nvinfer` -> `nvtracker` -> `nvdsosd`.

## 4. Formal Definition
- **Uncompressed 1080p RGB frame:** $1920 \times 1080 \times 3 \approx 6.22\text{ MB/frame}$ ($186.6\text{ MB/s}$ per 30 FPS stream).

## 5. Mathematical Derivation
Zero-copy NVMM eliminates PCIe host-device transfers ($\sim 2\times 186.6\text{ MB/s}$ per stream).

### Detailed Mechanics
1. **DeepStream Pipeline:** `uridecodebin` (NVDEC hardware H.264/H.265 decode into NVMM) -> `nvstreammux` (batches $B$ streams) -> `nvinfer` (TensorRT) -> `nvtracker` (IOU/NvDCF) -> `nvdsosd`.
2. **Jetson Thermal Throttling:** Sustained 100% GPU load raises SoC temperature; monitor `tegrastats` and lock clocks with `jetson_clocks` / `nvpmodel`.

## 6. Worked Examples
16 streams at 1080p30 would consume $\sim 3\text{ GB/s}$ of CPU-GPU copies without NVMM.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
GStreamer/DeepStream pipelines, RTSP reconnect handling, Jetson power modes (`nvpmodel`) and thermal throttling.

## 9. Limitations & Failure Modes
RTSP camera drops or variable frame rates stall `nvstreammux` if `batched-push-timeout` is misconfigured.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
NVIDIA DeepStream SDK Documentation; GStreamer Application Development Manual.
