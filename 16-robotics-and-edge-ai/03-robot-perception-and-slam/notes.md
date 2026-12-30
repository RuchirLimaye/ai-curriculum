# 03 - Robot Perception & SLAM — Notes

## 1. Problem Statement
Estimate 3D geometry from RGB-D/LiDAR and localize a robot while mapping unknown environments.

## 2. Prerequisites
[01-robotics-fundamentals](../01-robotics-fundamentals/README.md), [08-computer-vision/02-image-processing](../../08-computer-vision/02-image-processing/README.md)

## 3. Intuitive Explanation
Stereo/RGB-D back-projects depth $Z$ at pixel $(u,v)$ into 3D $(X,Y,Z)$. Wheel odometry drifts over time; SLAM fuses odometry with LiDAR/visual loop closures.

## 4. Formal Definition
- **Back-projection:** $X = (u - c_x) Z / f_x$, $Y = (v - c_y) Z / f_y$.

## 5. Mathematical Derivation
Dead-reckoning error grows unboundedly unless corrected by landmark/loop-closure observations.

## 6. Worked Examples
At $c_x=320, f_x=500, u=420, Z=2.0\text{ m}$: $X = (100/500)\cdot 2.0 = 0.4\text{ m}$.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
Autonomous mobile robots (AMRs), warehouse navigation, bin picking.

## 9. Limitations & Failure Modes
Glass/black surfaces fail RGB-D IR depth; featureless corridors cause LiDAR scan-matching drift.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Thrun, Burgard, Fox, *Probabilistic Robotics*.
