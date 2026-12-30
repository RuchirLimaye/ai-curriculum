# 02 - Image Processing & Camera Geometry — Notes

## 1. Problem Statement
Filter, transform, and geometrically project 2D images and 3D camera coordinates accurately.

## 2. Prerequisites
[01-image-fundamentals](../01-image-fundamentals/notes.md)

## 3. Intuitive Explanation
Spatial filters (Sobel, Gaussian) extract local edges/gradients; morphological ops (erosion/dilation) clean binary masks; the pinhole camera model maps 3D world points $(X,Y,Z)$ to 2D pixels $(u,v)$ via intrinsic $K$ and extrinsic $[R\mid t]$ matrices.

## 4. Formal Definition
- **Pinhole projection:** $s [u, v, 1]^\top = K [R \mid t] [X, Y, Z, 1]^\top$.
- **Homography:** $s p' = H p$ ($H \in \mathbb{R}^{3\times 3}$, 8 DoF) maps planar surfaces between views.

## 5. Mathematical Derivation
With $K = \begin{pmatrix}f_x & 0 & c_x\\ 0 & f_y & c_y\\ 0 & 0 & 1\end{pmatrix}$ and identity extrinsics, $u = f_x \frac{X}{Z} + c_x$, $v = f_y \frac{Y}{Z} + c_y$.

### Detailed Mechanics
1. **Separable Filters:** A 2D Gaussian $K\times K$ kernel factors into $1\times K$ followed by $K\times 1$, cutting cost from $O(K^2)$ to $O(2K)$ per pixel.
2. **Camera Extrinsics & Intrinsics:** $K$ maps camera-frame rays to pixels; $[R\mid t]$ transforms world coordinates to camera coordinates.

## 6. Worked Examples
For $f_x=f_y=500, c_x=320, c_y=240$, 3D point $(1, 0.5, 2)$ projects to $u = 500(0.5) + 320 = 570$, $v = 500(0.25) + 240 = 365$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Camera calibration, perspective bird's-eye-view homography for traffic/warehouse analytics, Sobel edge detection, morphological mask cleanup.

## 9. Limitations & Failure Modes
Radial lens distortion breaks linear pinhole projection near image corners without distortion coefficients $(k_1, k_2, p_1, p_2)$.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Hartley & Zisserman, *Multiple View Geometry in Computer Vision*; Szeliski, *Computer Vision: Algorithms and Applications*.
