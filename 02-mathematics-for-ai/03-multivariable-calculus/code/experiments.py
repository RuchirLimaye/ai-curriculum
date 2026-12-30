"""Experiment: Linear VJP check."""
from .implementation import linear_vjp

def run_experiment() -> dict:
    X = [[1.0, 2.0]]
    W = [[0.5, -1.0], [1.5, 2.0]]
    dY = [[1.0, 1.0]]
    _, dW, _ = linear_vjp(X, W, dY)
    return {"dW": dW}

if __name__ == "__main__":
    print(run_experiment())
