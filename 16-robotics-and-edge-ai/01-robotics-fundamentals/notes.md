# 01 - Robotics Fundamentals — Notes

## 1. Problem Statement
Transform 3D/2D poses across robot link frames and compute end-effector positions via forward/inverse kinematics.

## 2. Prerequisites
[02-mathematics-for-ai/01-linear-algebra](../../02-mathematics-for-ai/01-linear-algebra/README.md)

## 3. Intuitive Explanation
A 2D rigid-body transform $T(\theta, x, y) \in SE(2)$ combines rotation $R(\theta)$ and translation $(x,y)$ into a $3\times 3$ homogeneous matrix so frame chains multiply directly.

## 4. Formal Definition
- **2-link planar FK:** $x = l_1\cos\theta_1 + l_2\cos(\theta_1+\theta_2)$, $y = l_1\sin\theta_1 + l_2\sin(\theta_1+\theta_2)$.

## 5. Mathematical Derivation
Chaining $T_{0\to 2} = T_{0\to 1} T_{1\to 2}$ composes rotations and translations in one matrix product.

## 6. Worked Examples
With $l_1=1, l_2=1, \theta_1=0, \theta_2=\pi/2$: $(x, y) = (1.0, 1.0)$.

## 7. Implementation
See `code/` and `tests/test_module.py`.

## 8. Engineering Applications
Arm manipulation, mobile robot TF2 trees, camera-to-gripper hand-eye calibration.

## 9. Limitations & Failure Modes
Kinematic singularities (e.g., fully extended arm) make the Jacobian rank-deficient, causing infinite joint velocities in IK.

## 10. Assessment Questions
See [worksheet.md](worksheet.md).

## 11. Advanced Reading
Lynch & Park, *Modern Robotics*; Craig, *Introduction to Robotics*.
