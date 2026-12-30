# 10 - Video Analytics — Notes

## 1. Problem Statement
Process real-time multi-camera video streams with temporal consistency, bounded frame buffers, and backpressure.

## 2. Prerequisites
[05-segmentation-and-tracking](../05-segmentation-and-tracking/README.md)

## 3. Intuitive Explanation
Running inference on every 30 FPS frame wastes GPU compute when objects move slowly; frame sampling + temporal hysteresis (requiring $k$-of-$n$ frames) suppresses single-frame false alarms. Bounded queues drop stale frames under load.

## 4. Formal Definition
- **Frame budget:** $\text{max\_latency} \le 1 / \text{target\_fps}$ (e.g. $33.3\text{ ms}$ at $30\text{ FPS}$).

## 5. Mathematical Derivation
At 30 FPS across 8 streams, total throughput required is $240\text{ FPS}$ ($4.17\text{ ms/frame}$).

### Detailed Mechanics
1. **Backpressure & Ring Buffers:** In real-time video analytics, dropping the oldest frame in a bounded `maxlen=1..4` queue keeps latency real-time, whereas an unbounded queue causes multi-second lag and OOM.
2. **Temporal Hysteresis:** Requiring $k$-of-$n$ consecutive/windowed detections filters transient single-frame flicker.

## 6. Worked Examples
Hysteresis trigger: fire alert only if 3 of last 5 frames detect an intrusion.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Multi-camera RTSP analytics, temporal event debouncing, frame-drop backpressure policies.

## 9. Limitations & Failure Modes
Unbounded frame queues cause OOM and multi-second latency lag during traffic spikes.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
NVIDIA DeepStream SDK architecture; GStreamer pipeline design.
