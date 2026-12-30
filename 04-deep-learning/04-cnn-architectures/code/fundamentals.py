def conv2d_output_size(h: int, kernel: int, padding: int = 0, stride: int = 1) -> int:
    if stride <= 0 or kernel <= 0:
        raise ValueError("Invalid kernel/stride")
    return (h + 2 * padding - kernel) // stride + 1
