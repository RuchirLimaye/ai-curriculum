"""Linear and logistic regression: closed form and gradient descent."""
from __future__ import annotations

import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    """Numerically stable logistic function (tanh form never overflows)."""
    return 0.5 * (1.0 + np.tanh(0.5 * z))


class LinearRegression:
    """Minimises (1/2n)||Xw + b - y||^2 + (l2/2)||w||^2 (bias not regularised).

    solver="normal": closed form via the normal equations; solver="gd": batch gradient descent.
    Equivalent scikit-learn Ridge(alpha=n * l2).
    """

    def __init__(self, l2: float = 0.0, solver: str = "normal", lr: float = 0.1, epochs: int = 2000) -> None:
        if solver not in ("normal", "gd"):
            raise ValueError("solver must be 'normal' or 'gd'")
        self.l2, self.solver, self.lr, self.epochs = l2, solver, lr, epochs
        self.coef_: np.ndarray
        self.intercept_: float
        self.loss_history_: list[float] = []

    def fit(self, X: np.ndarray, y: np.ndarray) -> LinearRegression:
        n, d = X.shape
        Xb = np.c_[np.ones(n), X]                      # bias column
        reg = self.l2 * np.eye(d + 1)
        reg[0, 0] = 0.0                                # do not regularise the bias
        if self.solver == "normal":
            w = np.linalg.solve(Xb.T @ Xb / n + reg, Xb.T @ y / n)
        else:
            w = np.zeros(d + 1)
            for _ in range(self.epochs):
                resid = Xb @ w - y
                grad = Xb.T @ resid / n + reg @ w
                w -= self.lr * grad
                self.loss_history_.append(float(0.5 * np.mean(resid**2) + 0.5 * w @ reg @ w))
        self.intercept_, self.coef_ = float(w[0]), w[1:]
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return X @ self.coef_ + self.intercept_


class LogisticRegression:
    """Binary logistic regression trained with batch gradient descent.

    Loss: mean cross-entropy + (l2/2)||w||^2.  Gradient wrt w: X^T (p - y) / n + l2 * w.
    """

    def __init__(self, l2: float = 0.0, lr: float = 0.5, epochs: int = 1000, tol: float = 1e-9) -> None:
        self.l2, self.lr, self.epochs, self.tol = l2, lr, epochs, tol
        self.coef_: np.ndarray
        self.intercept_: float
        self.loss_history_: list[float] = []

    def fit(self, X: np.ndarray, y: np.ndarray) -> LogisticRegression:
        n, d = X.shape
        w, b = np.zeros(d), 0.0
        prev = np.inf
        for _ in range(self.epochs):
            p = sigmoid(X @ w + b)
            eps = 1e-12
            loss = -np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)) + 0.5 * self.l2 * (w @ w)
            self.loss_history_.append(float(loss))
            if abs(prev - loss) < self.tol:
                break
            prev = loss
            w -= self.lr * (X.T @ (p - y) / n + self.l2 * w)
            b -= self.lr * np.mean(p - y)
        self.coef_, self.intercept_ = w, float(b)
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return sigmoid(X @ self.coef_ + self.intercept_)

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        return (self.predict_proba(X) >= threshold).astype(int)
