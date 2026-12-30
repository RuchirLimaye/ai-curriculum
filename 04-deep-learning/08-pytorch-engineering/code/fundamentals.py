def effective_batch_size(micro_batch: int, accum_steps: int, num_gpus: int = 1) -> int:
    if micro_batch <= 0 or accum_steps <= 0 or num_gpus <= 0:
        raise ValueError("All factors must be positive")
    return micro_batch * accum_steps * num_gpus
