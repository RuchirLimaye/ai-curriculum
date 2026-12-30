def mixed_precision_adam_bytes(num_params: int, world_size: int = 1, zero_stage: int = 0) -> float:
    if num_params <= 0 or world_size <= 0 or zero_stage not in (0, 1, 2, 3):
        raise ValueError("Invalid distributed config")
    w = 2 * num_params
    g = 2 * num_params
    opt = 12 * num_params
    if zero_stage == 0:
        return float(w + g + opt)
    if zero_stage == 1:
        return float(w + g + opt / world_size)
    if zero_stage == 2:
        return float(w + (g + opt) / world_size)
    return float((w + g + opt) / world_size)
