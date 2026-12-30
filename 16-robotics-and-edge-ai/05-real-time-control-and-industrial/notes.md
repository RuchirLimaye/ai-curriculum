# 05 - Real-Time Control & Industrial Integration — Notes

## 1. Problem Statement
Guarantee deterministic sensor-to-actuator timing and integrate AI decisions with industrial PLCs (OPC UA, Modbus, MQTT).

## 2. Prerequisites
[02-ros2-architecture](../02-ros2-architecture/README.md), [08-computer-vision/12-edge-ai-and-deepstream](../../08-computer-vision/12-edge-ai-and-deepstream/README.md)

## 3. Intuitive Explanation
A 100 Hz control loop has a strict 10 ms deadline; missed deadlines cause oscillation or emergency stops. Industrial cells communicate over OPC UA, Modbus TCP, or MQTT with heartbeat watchdogs.

## 4. Formal Definition
- **Deadline miss:** $T_{\text{sense}} + T_{\text{infer}} + T_{\text{actuate}} > T_{\text{period}}$.

## 5. Mathematical Derivation
Watchdog timers trigger safe-stop if no heartbeat arrives within `timeout_ms`.

## 6. Worked Examples
100 Hz loop ($10\text{ ms}$ period) with $2\text{ ms}$ sense + $6\text{ ms}$ TRT infer + $1\text{ ms}$ actuate $= 9\text{ ms} \le 10\text{ ms}$ (meets deadline).

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
Robotic palletizing, Jetson Orin safety interlocks, OPC UA PLC bridges.

## 9. Limitations & Failure Modes
Python GC pauses and thermal throttling on Jetson cause tail-latency deadline misses.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
OPC UA Specification; NVIDIA Jetson Power & Thermal Guide.
