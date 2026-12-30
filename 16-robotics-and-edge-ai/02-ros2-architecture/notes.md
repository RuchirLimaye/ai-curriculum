# 02 - ROS 2 Architecture — Notes

## 1. Problem Statement
Design decoupled multi-node robot software with appropriate DDS QoS, executors, and lifecycle state machines.

## 2. Prerequisites
[01-robotics-fundamentals](../01-robotics-fundamentals/README.md)

## 3. Intuitive Explanation
Topics stream async pub/sub sensor data; Services handle short RPCs; Actions handle long-running preemptible goals (navigation) with feedback. QoS (`BEST_EFFORT` for high-rate camera frames vs `RELIABLE` for commands) must match between publisher and subscriber.

## 4. Formal Definition
- **QoS Compatibility:** A `BEST_EFFORT` publisher cannot connect to a `RELIABLE` subscriber.

## 5. Mathematical Derivation
Lifecycle nodes transition `unconfigured -> inactive -> active` so sensors/motors initialize safely.

## 6. Worked Examples
Camera driver (`BEST_EFFORT`, `VOLATILE`) vs Joint command (`RELIABLE`, `TRANSIENT_LOCAL`).

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
ROS 2 Humble/Jazzy perception-to-control graphs.

## 9. Limitations & Failure Modes
QoS mismatch causes silent zero-message topics without errors.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
ROS 2 Documentation (docs.ros.org); DDS Specification.
