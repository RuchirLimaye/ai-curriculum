"""Boss Fight starter: GridWorld Trajectory Returns."""


def compute_returns_per_step(rewards: list[float], gamma: float = 0.9) -> list[float]:
    """Return [G_0, G_1, ..., G_{T-1}] for a sequence of rewards."""
    raise NotImplementedError("Implement O(T) backward return computation here!")
