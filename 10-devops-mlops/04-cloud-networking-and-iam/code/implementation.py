def evaluate_iam(allows: set[str], denies: set[str], action: str) -> bool:
    if action in denies or "*" in denies:
        return False
    return action in allows or "*" in allows
