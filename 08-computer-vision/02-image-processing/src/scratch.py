"""Scratch implementations for Quest 02: 2D convolution and Sobel edge detection."""
import numpy as np


def conv_output_size(size: int, kernel: int, padding: int = 0, stride: int = 1) -> int:
    """Compute floor((size + 2*padding - kernel) / stride) + 1."""
    return (size + 2 * padding - kernel) // stride + 1


def conv2d(image: np.ndarray, kernel: np.ndarray, padding: int = 0, stride: int = 1) -> np.ndarray:
    """Apply 2D sliding-window convolution (cross-correlation) to a 2D grayscale array."""
    img = np.asarray(image, dtype=float)
    ker = np.asarray(kernel, dtype=float)
    kh, kw = ker.shape
    if padding > 0:
        img = np.pad(img, ((padding, padding), (padding, padding)), mode="constant")
    h, w = img.shape
    out_h = conv_output_size(h, kh, padding=0, stride=stride)
    out_w = conv_output_size(w, kw, padding=0, stride=stride)
    out = np.zeros((out_h, out_w), dtype=float)
    for i in range(out_h):
        for j in range(out_w):
            patch = img[i * stride : i * stride + kh, j * stride : j * stride + kw]
            out[i, j] = np.sum(patch * ker)
    return out


def sobel_edge_magnitude(image: np.ndarray) -> np.ndarray:
    """Compute Sobel gradient magnitude sqrt(Gx^2 + Gy^2) with same-size padding."""
    sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=float)
    sobel_y = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=float)
    gx = conv2d(image, sobel_x, padding=1, stride=1)
    gy = conv2d(image, sobel_y, padding=1, stride=1)
    return np.hypot(gx, gy)
