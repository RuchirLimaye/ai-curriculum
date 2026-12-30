"""Track A: DDP all-reduce simulation and ZeRO-1/2/3 memory calculator."""
import numpy as np


def all_reduce_mean(rank_grads: list[list[np.ndarray]]) -> list[np.ndarray]:
    """Average parameter gradients across N DDP ranks."""
    n_ranks = len(rank_grads)
    assert n_ranks > 0
    n_params = len(rank_grads[0])
    reduced = []
    for p_idx in range(n_params):
        stacked = np.stack([rank_grads[r][p_idx] for r in range(n_ranks)], axis=0)
        reduced.append(np.mean(stacked, axis=0))
    return reduced


def zero_memory_gb(num_params_billions: float, num_gpus: int, stage: int = 0) -> dict[str, float]:
    """Compute per-GPU static memory (GB) for mixed-precision Adam (2B W + 2B G + 12B Opt).
    1B params * 1 byte = 1 GB (using 1e9 convention).
    """
    assert stage in (0, 1, 2, 3), "stage must be 0 (DDP), 1, 2, or 3"
    w_gb = 2.0 * num_params_billions
    g_gb = 2.0 * num_params_billions
    opt_gb = 12.0 * num_params_billions

    if stage >= 1:
        opt_gb /= num_gpus
    if stage >= 2:
        g_gb /= num_gpus
    if stage == 3:
        w_gb /= num_gpus

    return {
        "weights_gb": w_gb,
        "grads_gb": g_gb,
        "optimizer_gb": opt_gb,
        "total_gb": w_gb + g_gb + opt_gb,
    }
