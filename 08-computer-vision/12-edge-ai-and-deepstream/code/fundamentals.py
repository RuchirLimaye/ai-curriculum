def raw_frame_bytes(width: int, height: int, channels: int = 3) -> int:
    if width <= 0 or height <= 0 or channels <= 0:
        raise ValueError("Dimensions must be positive")
    return width * height * channels
