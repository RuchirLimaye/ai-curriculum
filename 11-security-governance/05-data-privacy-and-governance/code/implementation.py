def is_expired(created_epoch: int, now_epoch: int, ttl_seconds: int) -> bool:
    if ttl_seconds <= 0:
        raise ValueError("ttl_seconds must be positive")
    return (now_epoch - created_epoch) > ttl_seconds
