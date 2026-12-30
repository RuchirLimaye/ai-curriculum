"""Scratch implementations for Quest 01: Image fundamentals, layouts, letterboxing."""
import numpy as np


def hwc_to_chw(img: np.ndarray) -> np.ndarray:
    """Convert (H, W, C) image to (C, H, W)."""
    return np.transpose(img, (2, 0, 1))


def chw_to_hwc(tensor: np.ndarray) -> np.ndarray:
    """Convert (C, H, W) tensor to (H, W, C)."""
    return np.transpose(tensor, (1, 2, 0))


def bgr_to_rgb(img: np.ndarray) -> np.ndarray:
    """Swap BGR channels to RGB along the last axis."""
    return img[..., ::-1].copy()


def rgb_to_grayscale(img: np.ndarray) -> np.ndarray:
    """Convert RGB (H, W, 3) to float64 grayscale (H, W) using ITU-R BT.601 weights."""
    arr = np.asarray(img, dtype=float)
    return 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]


def compute_letterbox_params(src_h: int, src_w: int, target_h: int, target_w: int) -> dict:
    """Compute aspect-ratio-preserving scale, resized dims, and padding."""
    scale = min(target_h / src_h, target_w / src_w)
    new_h = int(round(src_h * scale))
    new_w = int(round(src_w * scale))
    pad_h = target_h - new_h
    pad_w = target_w - new_w
    top = pad_h // 2
    bottom = pad_h - top
    left = pad_w // 2
    right = pad_w - left
    return {
        "scale": scale,
        "new_h": new_h,
        "new_w": new_w,
        "pad": (top, bottom, left, right),
    }


def intensity_histogram(gray: np.ndarray, bins: int = 256) -> np.ndarray:
    """Compute integer pixel histogram over [0, 255] for a grayscale image."""
    hist, _ = np.histogram(np.asarray(gray), bins=bins, range=(0, 256))
    return hist
