def hash_partition(key: str, num_partitions: int) -> int:
    if num_partitions <= 0:
        raise ValueError("num_partitions must be positive")
    return sum(ord(c) for c in key) % num_partitions
