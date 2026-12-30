"""Boss Fight starter: Beam Search Decoder."""
from typing import Callable
import numpy as np


def decode_beam(
    step_log_probs_fn: Callable[[list[int]], np.ndarray],
    start_id: int,
    eos_id: int,
    beam_width: int = 2,
    max_len: int = 6,
) -> list[int]:
    """Return the highest-scoring token ID sequence."""
    raise NotImplementedError("Implement beam search decoding here!")
