"""Boss Fight starter: Per-channel INT8 quantization."""
import numpy as np


def per_channel_int8_quantize(w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Quantize (C_out, C_in) weights per output row to int8, returning (q_int8, scales)."""
    raise NotImplementedError("Implement per-channel INT8 quantization here!")
