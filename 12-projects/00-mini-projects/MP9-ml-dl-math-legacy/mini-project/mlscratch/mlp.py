"""A small fully-connected neural network with manual backpropagation (softmax + cross-entropy)."""
from __future__ import annotations

import numpy as np


def softmax(z: np.ndarray) -> np.ndarray:
    z = z - z.max(axis=1, keepdims=True)        # stability: avoids overflow in exp
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


ACTIVATIONS = {
    "relu": (lambda z: np.maximum(0.0, z), lambda z, a: (z > 0).astype(z.dtype)),
    "tanh": (np.tanh, lambda z, a: 1.0 - a**2),
}


class MLP:
    """sizes = [n_inputs, hidden1, ..., n_classes]."""

    def __init__(self, sizes: list[int], activation: str = "relu", l2: float = 0.0, seed: int = 0) -> None:
        if activation not in ACTIVATIONS:
            raise ValueError(f"activation must be one of {list(ACTIVATIONS)}")
        self.sizes, self.activation, self.l2 = sizes, activation, l2
        rng = np.random.default_rng(seed)
        self.W: list[np.ndarray] = []
        self.b: list[np.ndarray] = []
        for fan_in, fan_out in zip(sizes[:-1], sizes[1:], strict=True):
            scale = np.sqrt(2.0 / fan_in) if activation == "relu" else np.sqrt(1.0 / fan_in)   # He / Xavier
            self.W.append(rng.normal(0, scale, size=(fan_in, fan_out)))
            self.b.append(np.zeros(fan_out))
        self.loss_history_: list[float] = []

    # ---- forward ----
    def _forward(self, X: np.ndarray):
        act, _ = ACTIVATIONS[self.activation]
        zs: list[np.ndarray] = []
        activations = [X]
        a = X
        for i, (W, b) in enumerate(zip(self.W, self.b, strict=True)):
            z = a @ W + b
            zs.append(z)
            a = z if i == len(self.W) - 1 else act(z)      # last layer: raw logits
            activations.append(a)
        return zs, activations

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return softmax(self._forward(X)[1][-1])

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.predict_proba(X).argmax(axis=1)

    # ---- loss and gradients ----
    def loss_and_grads(self, X: np.ndarray, y: np.ndarray):
        n = X.shape[0]
        zs, activations = self._forward(X)
        probs = softmax(activations[-1])
        eps = 1e-12
        loss = -np.mean(np.log(probs[np.arange(n), y] + eps))
        loss += 0.5 * self.l2 * sum(np.sum(W**2) for W in self.W)

        _, dact = ACTIVATIONS[self.activation]
        dZ = probs.copy()
        dZ[np.arange(n), y] -= 1.0
        dZ /= n                                          # d loss / d logits for softmax + CE
        dWs: list[np.ndarray] = [None] * len(self.W)     # type: ignore[list-item]
        dbs: list[np.ndarray] = [None] * len(self.W)     # type: ignore[list-item]
        for i in reversed(range(len(self.W))):
            dWs[i] = activations[i].T @ dZ + self.l2 * self.W[i]
            dbs[i] = dZ.sum(axis=0)
            if i > 0:
                dA = dZ @ self.W[i].T
                dZ = dA * dact(zs[i - 1], activations[i])
        return float(loss), dWs, dbs

    # ---- training ----
    def fit(self, X: np.ndarray, y: np.ndarray, epochs: int = 200, lr: float = 0.01, batch_size: int = 32,
            optimizer: str = "adam", seed: int = 0) -> MLP:
        rng = np.random.default_rng(seed)
        n = X.shape[0]
        params = self.W + self.b
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        beta1, beta2, eps, t = 0.9, 0.999, 1e-8, 0
        for _ in range(epochs):
            idx = rng.permutation(n)
            epoch_loss, batches = 0.0, 0
            for start in range(0, n, batch_size):
                batch = idx[start : start + batch_size]
                loss, dWs, dbs = self.loss_and_grads(X[batch], y[batch])
                grads = dWs + dbs
                t += 1
                for k, (p, g) in enumerate(zip(params, grads, strict=True)):
                    if optimizer == "adam":
                        m[k] = beta1 * m[k] + (1 - beta1) * g
                        v[k] = beta2 * v[k] + (1 - beta2) * g * g
                        m_hat, v_hat = m[k] / (1 - beta1**t), v[k] / (1 - beta2**t)
                        p -= lr * m_hat / (np.sqrt(v_hat) + eps)       # in-place update of W/b arrays
                    elif optimizer == "sgd":
                        p -= lr * g
                    else:
                        raise ValueError("optimizer must be 'adam' or 'sgd'")
                epoch_loss += loss
                batches += 1
            self.loss_history_.append(epoch_loss / batches)
        return self


def numerical_gradients(model: MLP, X: np.ndarray, y: np.ndarray, eps: float = 1e-6):
    """Central-difference gradients of the loss wrt every parameter (for gradient checking)."""
    out = []
    for params in (model.W, model.b):
        grads = []
        for p in params:
            g = np.zeros_like(p)
            it = np.nditer(p, flags=["multi_index"])
            for _ in it:
                idx = it.multi_index
                orig = p[idx]
                p[idx] = orig + eps
                plus = model.loss_and_grads(X, y)[0]
                p[idx] = orig - eps
                minus = model.loss_and_grads(X, y)[0]
                p[idx] = orig
                g[idx] = (plus - minus) / (2 * eps)
            grads.append(g)
        out.append(grads)
    return out


def relative_error(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.max(np.abs(a - b) / np.maximum(1e-8, np.abs(a) + np.abs(b))))
