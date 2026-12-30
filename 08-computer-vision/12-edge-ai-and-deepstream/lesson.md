# Quest 12: Edge AI & DeepStream (Zero-Copy NVMM, GStreamer & Jetson)

> **Chapter:** Computer Vision · **XP:** 130 · **Time:** ~4 hours  
> **Prerequisites:** `08-computer-vision/10-video-analytics`, `08-computer-vision/11-model-optimization`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` Part 4 §7.3–7.4 (Edge Deployment), [notes.md](notes.md).

---

## 1. 🎯 The Hook: Why Copying Decoded Frames Through CPU RAM Kills Multi-Stream Edge AI

A single uncompressed 1080p RGB frame is $1920 \times 1080 \times 3 \approx \mathbf{6.22\text{ MB}}$—that is **186.6 MB/s** at 30 FPS. Across 16 cameras, decoding on GPU, copying to CPU NumPy, and uploading back to GPU wastes **~6 GB/s** of memory bandwidth! **NVIDIA DeepStream** solves this with **NVMM (NVIDIA Memory Management)** zero-copy GPU buffers from hardware decode all the way to on-screen display.

---

## 2. 🏗️ DeepStream Pipeline & Edge Constraints

```
uridecodebin (NVDEC -> NVMM)
   └─▶ nvstreammux (batch B streams, batched-push-timeout)
          └─▶ nvinfer (TensorRT FP16/INT8)
                 └─▶ nvtracker (IoU / NvDCF)
                        └─▶ nvdsosd (GPU overlay) ─▶ sink / RTSP
```

### Key Pipeline Elements
- **`uridecodebin` (NVDEC):** Hardware-decodes H.264/H.265 directly into GPU NVMM memory.
- **`nvstreammux`:** Forms batches of $B$ frames across streams; `batched-push-timeout` prevents one stalled camera from blocking all other streams indefinitely.
- **`nvinfer`:** Runs the compiled TensorRT engine directly on NVMM tensors (zero CPU copy).
- **`nvtracker`:** Associates detections across frames via IoU or NvDCF visual correlation.

### Jetson Edge Operations
- **Power Modes (`nvpmodel`) & `jetson_clocks`:** Lock GPU/CPU/EMC clocks for deterministic latency.
- **Thermal Throttling:** Sustained 100% load raises SoC temperature until clocks throttle; monitor with `tegrastats`.

---

## 3. 🔨 Lab & Code Walkthrough

Explore [notes.md](notes.md), [worked-examples.md](worked-examples.md), and `code/`:
- Calculate PCIe / memory bandwidth saved by NVMM zero-copy across $N$ 1080p30 streams.
- Inspect `nvstreammux` batching and timeout parameters for variable-FPS RTSP cameras.
- Run `tests/test_module.py` to verify DeepStream pipeline budget & configuration checks.

---

## 4. 💥 Break It!

1. **Unplug 1 of 8 RTSP Cameras with `batched-push-timeout` Set Too High (or Infinite):** Why do the other 7 healthy streams freeze waiting for a full batch?
2. **Insert a CPU `videoconvert` Element Between `nvinfer` and `nvtracker`:** Watch GPU-to-CPU-to-GPU copies tank FPS and spike CPU usage to 100%.
3. **Run Jetson in Low-Power 10W Mode Without `tegrastats` Monitoring:** Latency passes in a 10-second test, then doubles after 15 minutes of thermal throttling.
