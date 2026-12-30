"""Track A: Epsilon-greedy and UCB1 multi-armed bandit solvers in NumPy."""
import numpy as np


def run_epsilon_greedy(means: np.ndarray, steps: int = 500, eps: float = 0.1, seed: int = 42):
    """Run incremental epsilon-greedy on Gaussian bandits with unit variance."""
    rng = np.random.default_rng(seed)
    k = len(means)
    Q = np.zeros(k)
    N = np.zeros(k)
    best_mu = float(np.max(means))
    regrets = np.zeros(steps)
    cum_regret = 0.0

    for t in range(steps):
        if rng.random() < eps:
            a = int(rng.integers(k))
        else:
            a = int(np.argmax(Q))
        r = rng.normal(means[a], 1.0)
        N[a] += 1.0
        Q[a] += (r - Q[a]) / N[a]
        cum_regret += best_mu - means[a]
        regrets[t] = cum_regret
    return Q, regrets


def run_ucb1(means: np.ndarray, steps: int = 500, c: float = 1.4, seed: int = 42):
    """Run UCB1 bandit algorithm."""
    rng = np.random.default_rng(seed)
    k = len(means)
    Q = np.zeros(k)
    N = np.zeros(k)
    best_mu = float(np.max(means))
    regrets = np.zeros(steps)
    cum_regret = 0.0

    for t in range(steps):
        if t < k:
            a = t
        else:
            ucb = Q + c * np.sqrt(np.log(t + 1) / N)
            a = int(np.argmax(ucb))
        r = rng.normal(means[a], 1.0)
        N[a] += 1.0
        Q[a] += (r - Q[a]) / N[a]
        cum_regret += best_mu - means[a]
        regrets[t] = cum_regret
    return Q, regrets
