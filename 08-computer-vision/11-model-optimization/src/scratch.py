"""Scratch implementations for Quest 11: INT8 Quantization & Throughput Calculator."""
import numpy as np


def quantize_int8_symmetric(tensor: np.ndarray) -> tuple[np.ndarray, float]:
    """Quantize a float tensor symmetrically into INT8 [-128, 127].

    Returns:
        (quantized_int8_array, scale)
    """
    arr = np.asarray(tensor, dtype=np.float32)
    max_abs = float(np.max(np.abs(arr))) if arr.size > 0 else 0.0
    if max_abs == 0.0:
        return np.zeros(arr.shape, dtype=np.int8), 1.0
    scale = max_abs / 127.0
    quantized = np.clip(np.round(arr / scale), -128, 127).astype(np.int8)
    return quantized, scale


def dequantize_int8_symmetric(q_tensor: np.ndarray, scale: float) -> np.ndarray:
    """Dequantize a symmetric INT8 tensor back to float32."""
    return np.asarray(q_tensor, dtype=np.float32) * float(scale)


def throughput_calculator(
    latency_ms: float,
    batch_size: int = 1,
    num_streams: int = 1,
) -> dict[str, float]:
    """Compute total FPS, per-stream FPS, and 30-FPS budget utilization from batch latency.

    Args:
        latency_ms: Inference latency for one batch of size `batch_size` in milliseconds.
        batch_size: Number of frames processed per forward pass.
        num_streams: Number of concurrent video streams sharing the engine.
    """
    if latency_ms <= 0.0:
        raise ValueError("latency_ms must be positive")
    if batch_size <= 0 or num_streams <= 0:
        raise ValueError("batch_size and num_streams must be positive")

    total_fps = (batch_size * 1000.0) / float(latency_ms)
    fps_per_stream = total_fps / float(num_streams)
    budget_ms_at_30fps = 1000.0 / (30.0 * num_streams / batch_size)
    return {
        "total_fps": total_fps,
        "fps_per_stream": fps_per_stream,
        "latency_per_frame_ms": float(latency_ms) / float(batch_size),
        "headroom_30fps": fps_per_stream / 30.0,
        "budget_ms_at_30fps": budget_ms_at_30fps,
    }
