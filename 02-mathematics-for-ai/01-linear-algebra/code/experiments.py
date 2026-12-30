"""Experiment: Dominant eigenvalue & norm verification."""
from .fundamentals import l2_norm
from .implementation import power_iteration

def run_experiment() -> dict:
    A = [[4.0, 1.0], [1.0, 3.0]]
    eig, vec = power_iteration(A)
    return {"dominant_eigenvalue": round(eig, 6), "norm": round(l2_norm(vec), 6)}

if __name__ == "__main__":
    print(run_experiment())
