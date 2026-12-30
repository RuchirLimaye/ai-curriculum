"""Experiment: Naive variance cancellation vs Welford."""
from .implementation import welford_mean_var

def run_experiment() -> dict:
    xs = [1e9 + 1.0, 1e9 + 2.0, 1e9 + 3.0]
    naive_var = (sum(x*x for x in xs)/3 - (sum(xs)/3)**2) * 3 / 2
    _, w_var = welford_mean_var(xs)
    return {"naive_var": naive_var, "welford_var": w_var}

if __name__ == "__main__":
    print(run_experiment())
