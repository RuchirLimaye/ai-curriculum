"""Starter stub: implement select_for_labeling(pool_probs, train_groups, pool_groups, k)."""
def select_for_labeling(pool_probs: list[list[float]], train_groups: set[str], pool_groups: list[str], k: int) -> list[int]:
    raise NotImplementedError("Filter out leaked groups and pick top-k highest entropy indices")
