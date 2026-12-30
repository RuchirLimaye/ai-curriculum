def check_group_leakage(train_groups: set[str], val_groups: set[str]) -> list[str]:
    return sorted(train_groups & val_groups)
