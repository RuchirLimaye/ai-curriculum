"""Track A: Impurity measures, Decision Tree Classifier, and Gradient Boosting Regressor from scratch."""
from dataclasses import dataclass
import numpy as np


def gini_impurity(y: np.ndarray) -> float:
    """Compute Gini impurity 1 - sum(p_c^2)."""
    if len(y) == 0:
        return 0.0
    _, counts = np.unique(y, return_counts=True)
    probs = counts / len(y)
    return float(1.0 - np.sum(probs ** 2))


def entropy_impurity(y: np.ndarray) -> float:
    """Compute Shannon entropy -sum(p_c * log2(p_c))."""
    if len(y) == 0:
        return 0.0
    _, counts = np.unique(y, return_counts=True)
    probs = counts / len(y)
    probs = probs[probs > 0]
    return float(-np.sum(probs * np.log2(probs)))


@dataclass
class _Node:
    feature: int | None = None
    threshold: float | None = None
    left: "_Node | None" = None
    right: "_Node | None" = None
    value: int | None = None


class DecisionTreeClassifierScratch:
    """CART-style binary Decision Tree classifier using Gini impurity."""

    def __init__(self, max_depth: int = 3, min_samples_split: int = 2):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.root_: _Node | None = None

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.root_ = self._build(np.asarray(X, dtype=float), np.asarray(y), depth=0)
        return self

    def _majority(self, y: np.ndarray) -> int:
        vals, counts = np.unique(y, return_counts=True)
        return int(vals[np.argmax(counts)])

    def _best_split(self, X: np.ndarray, y: np.ndarray):
        n, d = X.shape
        parent_gini = gini_impurity(y)
        best_gain, best_feat, best_thresh = 0.0, None, None
        for j in range(d):
            vals = np.unique(X[:, j])
            if len(vals) < 2:
                continue
            thresholds = 0.5 * (vals[:-1] + vals[1:])
            for t in thresholds:
                left_mask = X[:, j] <= t
                n_l = int(np.sum(left_mask))
                n_r = n - n_l
                if n_l == 0 or n_r == 0:
                    continue
                gain = parent_gini - (
                    (n_l / n) * gini_impurity(y[left_mask])
                    + (n_r / n) * gini_impurity(y[~left_mask])
                )
                if gain > best_gain:
                    best_gain, best_feat, best_thresh = gain, j, float(t)
        return best_feat, best_thresh, best_gain

    def _build(self, X: np.ndarray, y: np.ndarray, depth: int) -> _Node:
        if (
            depth >= self.max_depth
            or len(y) < self.min_samples_split
            or len(np.unique(y)) == 1
        ):
            return _Node(value=self._majority(y))
        feat, thresh, gain = self._best_split(X, y)
        if feat is None or gain <= 1e-12:
            return _Node(value=self._majority(y))
        mask = X[:, feat] <= thresh
        return _Node(
            feature=feat,
            threshold=thresh,
            left=self._build(X[mask], y[mask], depth + 1),
            right=self._build(X[~mask], y[~mask], depth + 1),
        )

    def _predict_one(self, x: np.ndarray, node: _Node) -> int:
        if node.value is not None:
            return node.value
        assert node.feature is not None and node.threshold is not None
        if x[node.feature] <= node.threshold:
            return self._predict_one(x, node.left)  # type: ignore[arg-type]
        return self._predict_one(x, node.right)  # type: ignore[arg-type]

    def predict(self, X: np.ndarray) -> np.ndarray:
        assert self.root_ is not None
        return np.array([self._predict_one(row, self.root_) for row in X])


class _StumpRegressor:
    """1-level regression stump minimizing squared error."""

    def fit(self, X: np.ndarray, y: np.ndarray):
        n, d = X.shape
        best_sse = np.inf
        self.feature_ = 0
        self.threshold_ = 0.0
        self.left_val_ = float(np.mean(y))
        self.right_val_ = float(np.mean(y))
        for j in range(d):
            vals = np.unique(X[:, j])
            if len(vals) < 2:
                continue
            for t in 0.5 * (vals[:-1] + vals[1:]):
                m = X[:, j] <= t
                if not np.any(m) or np.all(m):
                    continue
                lv, rv = float(np.mean(y[m])), float(np.mean(y[~m]))
                sse = float(np.sum((y[m] - lv) ** 2) + np.sum((y[~m] - rv) ** 2))
                if sse < best_sse:
                    best_sse = sse
                    self.feature_, self.threshold_ = j, float(t)
                    self.left_val_, self.right_val_ = lv, rv
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        m = X[:, self.feature_] <= self.threshold_
        return np.where(m, self.left_val_, self.right_val_)


class GradientBoostingRegressorScratch:
    """Sequential Gradient Boosting with MSE loss and regression stumps."""

    def __init__(self, n_estimators: int = 30, lr: float = 0.15):
        self.n_estimators = n_estimators
        self.lr = lr
        self.init_val_: float = 0.0
        self.stumps_: list[_StumpRegressor] = []
        self.train_mse_history_: list[float] = []

    def fit(self, X: np.ndarray, y: np.ndarray):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        self.init_val_ = float(np.mean(y))
        pred = np.full_like(y, self.init_val_, dtype=float)
        self.stumps_ = []
        self.train_mse_history_ = [float(np.mean((y - pred) ** 2))]
        for _ in range(self.n_estimators):
            residuals = y - pred
            stump = _StumpRegressor().fit(X, residuals)
            pred += self.lr * stump.predict(X)
            self.stumps_.append(stump)
            self.train_mse_history_.append(float(np.mean((y - pred) ** 2)))
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        pred = np.full(len(X), self.init_val_, dtype=float)
        for stump in self.stumps_:
            pred += self.lr * stump.predict(X)
        return pred
