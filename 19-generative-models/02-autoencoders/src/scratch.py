"""Track A: Bottleneck & Denoising Autoencoder from scratch in NumPy."""
import numpy as np


def ae_forward_and_loss(X_in: np.ndarray, X_target: np.ndarray, W1, b1, W2, b2):
    z = np.tanh(X_in @ W1 + b1)
    x_hat = z @ W2 + b2
    diff = x_hat - X_target
    loss = float(np.mean(diff ** 2))
    return loss, (X_in, z, diff)


def ae_backward(cache, W2: np.ndarray):
    X_in, z, diff = cache
    n_elem = diff.size
    dx_hat = (2.0 / n_elem) * diff
    dW2 = z.T @ dx_hat
    db2 = np.sum(dx_hat, axis=0)
    dz = dx_hat @ W2.T
    dz_pre = dz * (1.0 - z ** 2)
    dW1 = X_in.T @ dz_pre
    db1 = np.sum(dz_pre, axis=0)
    return dW1, db1, dW2, db2


def train_denoising_ae_scratch(
    X_clean: np.ndarray, noise_std: float = 0.25, bottleneck: int = 2, lr: float = 0.35, steps: int = 600, seed: int = 42
):
    """Train a tanh denoising autoencoder in pure NumPy."""
    rng = np.random.default_rng(seed)
    d = X_clean.shape[1]
    W1 = rng.normal(0, 0.3, size=(d, bottleneck))
    b1 = np.zeros(bottleneck)
    W2 = rng.normal(0, 0.3, size=(bottleneck, d))
    b2 = np.zeros(d)

    losses: list[float] = []
    for _ in range(steps):
        X_noisy = X_clean + rng.normal(0.0, noise_std, size=X_clean.shape)
        loss, cache = ae_forward_and_loss(X_noisy, X_clean, W1, b1, W2, b2)
        dW1, db1, dW2, db2 = ae_backward(cache, W2)
        W1 -= lr * dW1; b1 -= lr * db1
        W2 -= lr * dW2; b2 -= lr * db2
        losses.append(loss)

    return (W1, b1, W2, b2), losses
