# Quest 10: Video Analytics (Frame Budgets, Ring Buffers & Temporal Hysteresis)

> **Chapter:** Computer Vision · **XP:** 110 · **Time:** ~3 hours  
> **Prerequisites:** `08-computer-vision/05-segmentation-and-tracking`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` Part 4 §7 (System Design), [notes.md](notes.md).

---

## 1. 🎯 The Hook: Why Your 30 FPS Detector Looks Great on a Video File—and Dies on a Live Camera

An offline MP4 never pushes back when your model takes `80 ms` per frame—it just finishes slower. A live 30 FPS RTSP camera keeps pumping a new frame every **33.3 ms**. With an unbounded queue, your pipeline falls further and further behind until it OOMs; with no temporal smoothing, a single-frame false positive triggers a siren.

---

## 2. ⚙️ Real-Time Stream Mechanics

### Frame Budget & Multi-Stream Math
$$\text{Latency Budget} \le \frac{1000\text{ ms}}{\text{Target FPS} \times N_{\text{streams}}}$$
- Single 30 FPS stream: $1000 / 30 = 33.3\text{ ms/frame}$.
- 8 streams at 30 FPS ($240\text{ FPS}$ total): **$4.17\text{ ms/frame}$** average!

### Backpressure & Ring Buffers
- **Unbounded Queue (Anti-Pattern):** Producer (30 FPS) outpaces consumer (15 FPS) $\to$ queue grows by 15 frames/sec $\to$ multi-second lag and OOM crash.
- **Bounded Ring Buffer (`maxlen = 1..4`, drop-oldest):** Always processes the *freshest* frame, bounding end-to-end latency at the cost of controlled frame skipping.

### Temporal Hysteresis ($k$-of-$n$ Debouncing)
- Require **$k$ detections out of the last $n$ frames** (e.g., 3-of-5) to trigger an alert, and a separate cooldown/clear threshold to reset—eliminating single-frame flicker.

---

## 3. 🔨 Lab & Code Walkthrough

Explore [notes.md](notes.md), [worked-examples.md](worked-examples.md), and `code/`:
- Calculate per-frame budgets for multi-camera deployments.
- Simulate a bounded ring buffer vs. an unbounded queue under bursty inference latency.
- Run `tests/test_module.py` to test temporal hysteresis and frame-drop logic.

---

## 4. 💥 Break It!

1. **Use `queue.Queue()` (Infinite Size) Between RTSP Decode and GPU Inference:** Simulate 25 FPS inference on a 30 FPS stream for 10 minutes—how stale is the alert by minute 10?
2. **Trigger Alarms on 1-of-1 Frame:** A single motion-blur false positive fires an industrial line stop.
3. **Run Heavy Detection on Every Frame When Motion Is Zero:** Why can frame-skipping or motion-gated inference cut GPU load by 5×?
