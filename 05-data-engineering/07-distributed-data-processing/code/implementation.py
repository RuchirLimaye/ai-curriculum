from .fundamentals import hash_partition
def detect_skew(keys: list[str], num_partitions: int, threshold: float = 2.0) -> tuple[bool, list[int]]:
    counts = [0] * num_partitions
    for k in keys:
        counts[hash_partition(k, num_partitions)] += 1
    avg = len(keys) / num_partitions if keys else 0.0
    is_skewed = any(c > threshold * avg for c in counts) if avg > 0 else False
    return is_skewed, counts
