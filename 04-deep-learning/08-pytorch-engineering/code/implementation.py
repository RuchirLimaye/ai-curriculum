def scaled_accum_losses(micro_losses: list[float], accum_steps: int) -> list[float]:
    if accum_steps <= 0:
        raise ValueError("accum_steps must be positive")
    return [loss / accum_steps for loss in micro_losses]
