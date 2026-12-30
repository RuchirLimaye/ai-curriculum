def receptive_field(layers: list[tuple[int, int]]) -> int:
    # layers: list of (kernel_size, stride)
    r, jump = 1, 1
    for k, s in layers:
        r += (k - 1) * jump
        jump *= s
    return r
