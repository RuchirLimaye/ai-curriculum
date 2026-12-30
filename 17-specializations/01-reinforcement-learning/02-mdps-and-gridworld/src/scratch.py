"""Track A: GridWorld MDP and discounted return G_t from scratch."""
import numpy as np

ACTIONS = {0: (-1, 0), 1: (0, 1), 2: (1, 0), 3: (0, -1)}  # Up, Right, Down, Left


class GridWorld:
    """4x4 GridWorld MDP with start (0,0), goal (3,3), and a wall at (1,1)."""

    def __init__(self, size: int = 4, wall: tuple[int, int] = (1, 1), goal: tuple[int, int] = (3, 3)):
        self.size = size
        self.wall = wall
        self.goal = goal
        self.state = (0, 0)

    def reset(self) -> tuple[int, int]:
        self.state = (0, 0)
        return self.state

    def step(self, action: int) -> tuple[tuple[int, int], float, bool]:
        if self.state == self.goal:
            return self.state, 0.0, True
        dr, dc = ACTIONS[action]
        nr = int(np.clip(self.state[0] + dr, 0, self.size - 1))
        nc = int(np.clip(self.state[1] + dc, 0, self.size - 1))
        nxt = (nr, nc) if (nr, nc) != self.wall else self.state
        self.state = nxt
        done = nxt == self.goal
        reward = 10.0 if done else -1.0
        return nxt, reward, done


def discounted_return(rewards: list[float], gamma: float = 0.9) -> float:
    """Compute G_0 = sum_{k=0}^{T-1} gamma^k * r_k."""
    g = 0.0
    for r in reversed(rewards):
        g = r + gamma * g
    return float(g)
