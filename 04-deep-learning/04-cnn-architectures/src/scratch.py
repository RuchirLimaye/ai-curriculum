"""Track A: 2D multi-channel convolution and max pooling from scratch in NumPy."""
import numpy as np


def conv_output_size(size: int, kernel: int, stride: int = 1, padding: int = 0) -> int:
    return (size + 2 * padding - kernel) // stride + 1


def conv2d_scratch(
    x: np.ndarray,
    weight: np.ndarray,
    bias: np.ndarray | None = None,
    stride: int = 1,
    padding: int = 0,
) -> np.ndarray:
    """Compute 2D convolution matching PyTorch nn.Conv2d layout:
    x: (N, C_in, H, W), weight: (C_out, C_in, kH, kW), bias: (C_out,)
    """
    N, C_in, H, W = x.shape
    C_out, C_w, kH, kW = weight.shape
    assert C_in == C_w, "Input channels must match kernel channels"

    H_out = conv_output_size(H, kH, stride, padding)
    W_out = conv_output_size(W, kW, stride, padding)

    if padding > 0:
        x_pad = np.pad(x, ((0, 0), (0, 0), (padding, padding), (padding, padding)), mode="constant")
    else:
        x_pad = x

    out = np.zeros((N, C_out, H_out, W_out), dtype=x.dtype)
    for i in range(H_out):
        for j in range(W_out):
            hs, ws = i * stride, j * stride
            patch = x_pad[:, :, hs : hs + kH, ws : ws + kW]  # (N, C_in, kH, kW)
            # Contract over (C_in, kH, kW) -> (N, C_out)
            out[:, :, i, j] = np.einsum("nchw,ochw->no", patch, weight)

    if bias is not None:
        out += bias.reshape(1, C_out, 1, 1)
    return out


def maxpool2d_scratch(x: np.ndarray, kernel_size: int = 2, stride: int = 2) -> np.ndarray:
    N, C, H, W = x.shape
    H_out = conv_output_size(H, kernel_size, stride, 0)
    W_out = conv_output_size(W, kernel_size, stride, 0)
    out = np.zeros((N, C, H_out, W_out), dtype=x.dtype)
    for i in range(H_out):
        for j in range(W_out):
            hs, ws = i * stride, j * stride
            out[:, :, i, j] = np.max(x[:, :, hs : hs + kernel_size, ws : ws + kernel_size], axis=(2, 3))
    return out
