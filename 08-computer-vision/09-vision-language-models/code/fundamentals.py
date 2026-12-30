def num_patch_tokens(height: int, width: int, patch_size: int) -> int:
    if height <= 0 or width <= 0 or patch_size <= 0:
        raise ValueError("Dimensions must be positive")
    return (height // patch_size) * (width // patch_size)
