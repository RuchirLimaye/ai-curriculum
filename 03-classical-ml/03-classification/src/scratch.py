"""Track A: Logistic Regression, k-NN, Gaussian Naive Bayes, and Linear SVM from scratch."""
import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    z = np.clip(np.asarray(z, dtype=float), -500.0, 500.0)
    return 1.0 / (1.0 + np.exp(-z))


def fit_logistic_gd(
    X: np.ndarray, y: np.ndarray, lr: float = 0.1, steps: int = 1500, lam: float = 0.0
):
    """Binary Logistic Regression via gradient descent on cross-entropy + L2."""
    n, d = X.shape
    w = np.zeros(d, dtype=float)
    b = 0.0
    for _ in range(steps):
        p = sigmoid(X @ w + b)
        err = p - y
        gw = (X.T @ err) / n + lam * w
        gb = float(np.mean(err))
        w -= lr * gw
        b -= lr * gb
    return w, b


def predict_logistic_proba(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    return sigmoid(X @ w + b)


def knn_predict(X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray, k: int = 3) -> np.ndarray:
    """Multi-class k-NN classifier using Euclidean distance."""
    dists = np.linalg.norm(X_test[:, None, :] - X_train[None, :, :], axis=2)
    nn_idx = np.argsort(dists, axis=1)[:, :k]
    preds = []
    for row in nn_idx:
        vals, counts = np.unique(y_train[row], return_counts=True)
        preds.append(vals[np.argmax(counts)])
    return np.asarray(preds)


class GaussianNaiveBayesScratch:
    """Gaussian Naive Bayes classifier from scratch."""

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.classes_ = np.unique(y)
        n = len(y)
        self.priors_ = np.array([np.mean(y == c) for c in self.classes_])
        self.means_ = np.array([X[y == c].mean(axis=0) for c in self.classes_])
        self.vars_ = np.array([X[y == c].var(axis=0) + 1e-9 for c in self.classes_])
        return self

    def _log_likelihood(self, X: np.ndarray) -> np.ndarray:
        scores = []
        for idx in range(len(self.classes_)):
            mean = self.means_[idx]
            var = self.vars_[idx]
            log_prob = -0.5 * np.sum(np.log(2.0 * np.pi * var) + ((X - mean) ** 2) / var, axis=1)
            scores.append(np.log(self.priors_[idx]) + log_prob)
        return np.column_stack(scores)

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.classes_[np.argmax(self._log_likelihood(X), axis=1)]


def fit_linear_svm_hinge(
    X: np.ndarray, y_pm1: np.ndarray, C: float = 1.0, lr: float = 0.01, steps: int = 1500
):
    """Linear SVM via subgradient descent on L2 + C * hinge loss for y in {-1, +1}."""
    n, d = X.shape
    w = np.zeros(d, dtype=float)
    b = 0.0
    for _ in range(steps):
        margins = y_pm1 * (X @ w + b)
        active = margins < 1.0
        gw = w - C * (X[active].T @ y_pm1[active]) / n
        gb = -C * float(np.sum(y_pm1[active])) / n
        w -= lr * gw
        b -= lr * gb
    return w, b
