"""Track A: Hoeffding generalization bound and empirical Bias-Variance decomposition."""
import numpy as np


def hoeffding_bound(n: int, delta: float = 0.05, num_hypotheses: int = 1) -> float:
    """Return epsilon such that P(|R(h) - R_hat(h)| <= epsilon) >= 1 - delta."""
    return float(np.sqrt(np.log(2.0 * num_hypotheses / delta) / (2.0 * n)))


def empirical_bias_variance_decomposition(
    fit_predict_fn,
    x_eval: np.ndarray,
    true_fn,
    n_trials: int = 100,
    n_samples: int = 40,
    noise_std: float = 0.3,
    seed: int = 42,
):
    """Estimate (bias_sq, variance, noise_var, total_mse) over repeated training draws."""
    rng = np.random.default_rng(seed)
    preds = np.zeros((n_trials, len(x_eval)), dtype=float)
    for t in range(n_trials):
        x_tr = rng.uniform(-3.0, 3.0, size=n_samples)
        y_tr = true_fn(x_tr) + rng.normal(0.0, noise_std, size=n_samples)
        preds[t] = fit_predict_fn(x_tr, y_tr, x_eval)

    y_true_clean = true_fn(x_eval)
    mean_pred = preds.mean(axis=0)
    bias_sq = float(np.mean((mean_pred - y_true_clean) ** 2))
    variance = float(np.mean(np.var(preds, axis=0)))
    noise_var = float(noise_std ** 2)
    y_noisy = y_true_clean[None, :] + rng.normal(0.0, noise_std, size=(n_trials, len(x_eval)))
    total_mse = float(np.mean((y_noisy - preds) ** 2))
    return bias_sq, variance, noise_var, total_mse
