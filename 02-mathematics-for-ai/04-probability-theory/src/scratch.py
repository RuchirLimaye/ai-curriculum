"""Track A: Bayes update, Gaussian PDF, expectation/variance, and coin-bias inference."""
import numpy as np


def bayes_update(prior: np.ndarray, likelihood: np.ndarray) -> np.ndarray:
    """Compute normalized discrete posterior P(H|D) propto P(D|H) * P(H)."""
    unnorm = np.asarray(prior, dtype=float) * np.asarray(likelihood, dtype=float)
    total = float(np.sum(unnorm))
    if total == 0.0:
        raise ValueError("Zero total probability: prior and likelihood have no overlap.")
    return unnorm / total


def gaussian_pdf(x: np.ndarray | float, mu: float = 0.0, sigma: float = 1.0) -> np.ndarray | float:
    """Evaluate 1D Normal(mu, sigma^2) probability density function."""
    x_arr = np.asarray(x, dtype=float)
    coeff = 1.0 / (sigma * np.sqrt(2.0 * np.pi))
    return coeff * np.exp(-0.5 * ((x_arr - mu) / sigma) ** 2)


def expectation_and_variance(probs: np.ndarray, values: np.ndarray) -> tuple[float, float]:
    """Compute E[X] and Var(X) = E[X^2] - (E[X])^2 for a discrete distribution."""
    p = np.asarray(probs, dtype=float)
    v = np.asarray(values, dtype=float)
    ex = float(np.sum(p * v))
    ex2 = float(np.sum(p * (v ** 2)))
    var = max(0.0, ex2 - ex * ex)
    return ex, var


def bayesian_coin_grid(heads: int, tails: int, n_grid: int = 101) -> tuple[np.ndarray, np.ndarray]:
    """Update a uniform grid prior over coin bias theta in [0, 1] via Bayes' theorem."""
    theta = np.linspace(0.0, 1.0, n_grid)
    prior = np.ones(n_grid, dtype=float) / n_grid
    likelihood = (theta ** heads) * ((1.0 - theta) ** tails)
    posterior = bayes_update(prior, likelihood)
    return theta, posterior
