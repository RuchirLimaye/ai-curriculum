"""Experiment: Verify Jensen inequality E[X^2] >= (E[X])^2."""
from .implementation import mean

def run_experiment() -> dict:
    xs = [-2.0, -1.0, 0.0, 1.0, 2.0]
    ex = mean(xs)
    ex2 = mean([x * x for x in xs])
    return {"f(E[X])": ex * ex, "E[f(X)]": ex2, "holds": ex * ex <= ex2}

if __name__ == "__main__":
    print(run_experiment())
