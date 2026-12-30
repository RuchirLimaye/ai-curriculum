# 04 - Motion Planning & Simulation (Sim2Real) — Notes

## 1. Problem Statement
Plan collision-free paths in configuration space and validate policies in simulation before physical hardware.

## 2. Prerequisites
[03-robot-perception-and-slam](../03-robot-perception-and-slam/README.md)

## 3. Intuitive Explanation
Grid planners (A*) and sampling planners (RRT) search C-space around obstacles. Gazebo/Isaac Sim enable domain randomization to bridge the Sim2Real gap; VLA models map vision + language instructions to actions.

## 4. Formal Definition
- **Circle collision check:** $\|p - c\|_2 \le r_{\text{obs}} + r_{\text{robot}}$.

## 5. Mathematical Derivation
Inflating obstacles by $r_{\text{robot}}$ reduces robot collision checking to a point-in-C-space test.

## 6. Worked Examples
Obstacle at $(5,0)$ radius $1$, robot radius $0.5$: point $(4,0)$ has distance $1.0 \le 1.5 \implies$ collision.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
MoveIt 2 arm trajectories, warehouse AMR path planning, Isaac Sim domain randomization.

## 9. Limitations & Failure Modes
Policies overfitted to clean simulator physics fail on real friction, lighting, and latency.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
LaValle, *Planning Algorithms*; OpenVLA / Isaac Sim Docs.
