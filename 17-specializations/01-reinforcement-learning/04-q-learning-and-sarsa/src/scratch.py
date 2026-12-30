"""Track A: CliffWalking MDP + tabular Q-learning and SARSA in NumPy."""
import numpy as np

ACTIONS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # U, R, D, L


class CliffWalking:
    """Classic 4x12 CliffWalking: start=(3,0), goal=(3,11), cliff=(3,1..10)."""

    def __init__(self):
        self.rows, self.cols = 4, 12
        self.n_states = self.rows * self.cols
        self.n_actions = 4
        self.start = (3, 0)
        self.goal = (3, 11)
        self.state = self.start

    def _id(self, rc: tuple[int, int]) -> int:
        return rc[0] * self.cols + rc[1]

    def reset(self) -> int:
        self.state = self.start
        return self._id(self.state)

    def step(self, action: int) -> tuple[int, float, bool]:
        dr, dc = ACTIONS[action]
        nr = int(np.clip(self.state[0] + dr, 0, self.rows - 1))
        nc = int(np.clip(self.state[1] + dc, 0, self.cols - 1))
        if nr == 3 and 1 <= nc <= 10:
            self.state = self.start
            return self._id(self.state), -100.0, False
        self.state = (nr, nc)
        done = self.state == self.goal
        return self._id(self.state), (-1.0 if not done else 0.0), done


def _eps_greedy(Q: np.ndarray, s: int, eps: float, rng: np.random.Generator) -> int:
    if rng.random() < eps:
        return int(rng.integers(Q.shape[1]))
    return int(np.argmax(Q[s]))


def train_q_learning(episodes: int = 300, alpha: float = 0.5, gamma: float = 0.99, eps: float = 0.1, seed: int = 42):
    rng = np.random.default_rng(seed)
    env = CliffWalking()
    Q = np.zeros((env.n_states, env.n_actions))
    returns = []
    for _ in range(episodes):
        s = env.reset()
        ep_ret = 0.0
        for _ in range(200):
            a = _eps_greedy(Q, s, eps, rng)
            ns, r, done = env.step(a)
            td_target = r + (0.0 if done else gamma * np.max(Q[ns]))
            Q[s, a] += alpha * (td_target - Q[s, a])
            s = ns
            ep_ret += r
            if done:
                break
        returns.append(ep_ret)
    return Q, np.array(returns)


def train_sarsa(episodes: int = 300, alpha: float = 0.5, gamma: float = 0.99, eps: float = 0.1, seed: int = 42):
    rng = np.random.default_rng(seed)
    env = CliffWalking()
    Q = np.zeros((env.n_states, env.n_actions))
    returns = []
    for _ in range(episodes):
        s = env.reset()
        a = _eps_greedy(Q, s, eps, rng)
        ep_ret = 0.0
        for _ in range(200):
            ns, r, done = env.step(a)
            na = _eps_greedy(Q, ns, eps, rng)
            td_target = r + (0.0 if done else gamma * Q[ns, na])
            Q[s, a] += alpha * (td_target - Q[s, a])
            s, a = ns, na
            ep_ret += r
            if done:
                break
        returns.append(ep_ret)
    return Q, np.array(returns)
