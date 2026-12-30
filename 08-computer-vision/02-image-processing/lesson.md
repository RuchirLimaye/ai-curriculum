# Quest 02: Image Processing & Convolution From Scratch

> **Chapter:** Computer Vision · **XP:** 100 · **Time:** ~3 hours  
> **Prerequisites:** `08-computer-vision/01-image-fundamentals`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` §2, [notes.md](notes.md).

---

## 1. 🎯 The Hook: Every CNN Is Just Learned Sliding-Window Templates

Before deep neural networks, engineers hand-crafted 3×3 kernels to blur noise (Gaussian), detect edges (Sobel), and sharpen details. A Convolutional Neural Network simply **learns** those kernel weights via backpropagation—so understanding 2D convolution, padding, stride, and Sobel gradients gives you x-ray vision into every feature map!

---

## 2. 📐 Core Math

- **2D Cross-Correlation / Convolution (valid / padded):**
  $$(I * K)[i, j] = \sum_{u=0}^{K_h-1} \sum_{v=0}^{K_w-1} I[i \cdot S + u,\, j \cdot S + v] \cdot K[u, v]$$
- **Output Spatial Size:**
  $$H_{\text{out}} = \left\lfloor \frac{H + 2P - K}{S} \right\rfloor + 1$$
- **Classic Kernels:**
  - **Sobel $G_x$:** $\begin{bmatrix}-1 & 0 & 1 \\ -2 & 0 & 2 \\ -1 & 0 & 1\end{bmatrix}$ detects vertical edges (horizontal gradient).
  - **Edge Magnitude:** $G = \sqrt{G_x^2 + G_y^2}$.
  - **Box / Gaussian Blur:** Low-pass filter whose weights sum to `1.0`, smoothing high-frequency noise.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `conv_output_size(size, kernel, padding, stride)`: Exact spatial output dimension formula.
- `conv2d(image, kernel, padding=0, stride=1)`: Pure NumPy 2D sliding-window convolution.
- `sobel_edge_magnitude(image)`: Computes $\sqrt{G_x^2 + G_y^2}$ using Sobel $3\times 3$ kernels.

---

## 4. 💥 Break It!

1. **Unnormalized Blur Kernel:** Forget to divide the $3\times 3$ Gaussian kernel by its sum (`16`). Why does the image turn blindingly white?
2. **Zero Padding on Deep Stacks:** Apply `3x3` conv with `padding=0` 20 times on a `32x32` image. What happens to the spatial dimensions?
3. **Stride > Kernel Size:** Set `stride=4, kernel=3`. Which pixels are completely skipped?
