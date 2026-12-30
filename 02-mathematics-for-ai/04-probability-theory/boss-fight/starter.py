"""Boss Fight (Arcade A1) starter: Guess My Number Bayesian Bot."""
import numpy as np


class BayesianNumberBot:
    """Maintains a posterior belief over integers 1..n_max under noisy oracle hints."""

    def __init__(self, n_max: int = 100, noise: float = 0.15):
        self.n_max = n_max
        self.noise = noise
        self.numbers = np.arange(1, n_max + 1)
        self.belief = np.ones(n_max, dtype=float) / n_max

    def next_guess(self) -> int:
        """Return the posterior median (or MAP) integer in 1..n_max."""
        raise NotImplementedError("Pick the posterior median of self.belief!")

    def update(self, guess: int, hint: str) -> None:
        """Update self.belief given guess and hint in {'higher', 'lower', 'correct'}."""
        raise NotImplementedError("Compute P(hint | number, guess) and apply Bayes' rule!")
