"""Track A: Pure-NumPy CartPole environment, ReplayBuffer, and TD target helper."""
import math
import numpy as np


class CartPoleEnv:
    """Standard CartPole-v1 dynamics in NumPy (zero external gym dependency)."""

    def __init__(self, seed: int = 42):
        self.gravity = 9.8
        self.masscart = 1.0
        self.masspole = 0.1
        self.total_mass = self.masspole + self.masscart
        self.length = 0.5
        self.polemass_length = self.masspole * self.length
        self.force_mag = 10.0
        self.tau = 0.02
        self.theta_threshold = 12 * 2 * math.pi / 360
        self.x_threshold = 2.4
        self.rng = np.random.default_rng(seed)
        self.state = np.zeros(4, dtype=np.float32)
        self.steps = 0

    def reset(self) -> np.ndarray:
        self.state = self.rng.uniform(-0.05, 0.05, size=4).astype(np.float32)
        self.steps = 0
        return self.state.copy()

    def step(self, action: int) -> tuple[np.ndarray, float, bool]:
        x, x_dot, theta, theta_dot = [float(v) for v in self.state]
        force = self.force_mag if action == 1 else -self.force_mag
        costheta, sintheta = math.cos(theta), math.sin(theta)
        temp = (force + self.polemass_length * theta_dot ** 2 * sintheta) / self.total_mass
        thetaacc = (self.gravity * sintheta - costheta * temp) / (
            self.length * (4.0 / 3.0 - self.masspole * costheta ** 2 / self.total_mass)
        )
        xacc = temp - self.polemass_length * thetaacc * costheta / self.total_mass
        x += self.tau * x_dot
        x_dot += self.tau * xacc
        theta += self.tau * theta_dot
        theta_dot += self.tau * thetaacc
        self.state = np.array([x, x_dot, theta, theta_dot], dtype=np.float32)
        self.steps += 1
        terminated = (
            x < -self.x_threshold
            or x > self.x_threshold
            or theta < -self.theta_threshold
            or theta > self.theta_threshold
        )
        done = terminated or self.steps >= 200
        return self.state.copy(), 1.0, done


class ReplayBuffer:
    def __init__(self, capacity: int = 5000, seed: int = 42):
        self.capacity = capacity
        self.buf: list[tuple[np.ndarray, int, float, np.ndarray, bool]] = []
        self.pos = 0
        self.rng = np.random.default_rng(seed)

    def push(self, s: np.ndarray, a: int, r: float, ns: np.ndarray, done: bool):
        item = (s, a, r, ns, done)
        if len(self.buf) < self.capacity:
            self.buf.append(item)
        else:
            self.buf[self.pos] = item
        self.pos = (self.pos + 1) % self.capacity

    def sample(self, batch_size: int):
        idx = self.rng.choice(len(self.buf), size=batch_size, replace=False)
        s, a, r, ns, d = zip(*(self.buf[i] for i in idx))
        return (
            np.stack(s).astype(np.float32),
            np.array(a, dtype=np.int64),
            np.array(r, dtype=np.float32),
            np.stack(ns).astype(np.float32),
            np.array(d, dtype=np.float32),
        )

    def __len__(self) -> int:
        return len(self.buf)


def compute_td_targets(rewards: np.ndarray, next_q_values: np.ndarray, dones: np.ndarray, gamma: float = 0.99) -> np.ndarray:
    """Compute r + gamma * (1 - done) * max_a Q_target(s', a)."""
    max_next_q = np.max(next_q_values, axis=1)
    return rewards + gamma * (1.0 - dones) * max_next_q
