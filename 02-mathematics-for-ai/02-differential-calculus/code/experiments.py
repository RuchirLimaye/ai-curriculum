"""Experiment: Finite-difference error vs step size h."""
from .fundamentals import sigmoid, sigmoid_grad, central_diff

def run_experiment() -> list[tuple[float, float]]:
    exact = sigmoid_grad(1.0)
    return [(h, abs(central_diff(sigmoid, 1.0, h) - exact)) for h in [1e-1, 1e-3, 1e-5, 1e-7]]

if __name__ == "__main__":
    print(run_experiment())
