def pipeline_bubble_fraction(num_stages: int, num_microbatches: int) -> float:
    if num_stages <= 0 or num_microbatches <= 0:
        raise ValueError("Stages and microbatches must be positive")
    return (num_stages - 1) / (num_microbatches + num_stages - 1)
