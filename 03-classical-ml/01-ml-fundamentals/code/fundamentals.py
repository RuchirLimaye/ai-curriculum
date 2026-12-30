def train_val_test_split(items: list, train_frac: float = 0.7, val_frac: float = 0.15) -> tuple[list, list, list]:
    if not items or train_frac + val_frac >= 1.0 or train_frac <= 0 or val_frac <= 0:
        raise ValueError("Invalid split fractions or empty items")
    n = len(items)
    t_end = int(n * train_frac)
    v_end = t_end + int(n * val_frac)
    return items[:t_end], items[t_end:v_end], items[v_end:]
