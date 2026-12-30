def cidr_total_ips(prefix_len: int) -> int:
    if not (0 <= prefix_len <= 32):
        raise ValueError("prefix_len must be in [0, 32]")
    return 1 << (32 - prefix_len)
