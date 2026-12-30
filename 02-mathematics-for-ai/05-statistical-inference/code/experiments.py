"""Experiment: MLE vs MAP under small sample size."""
from .fundamentals import bernoulli_mle, bernoulli_map_beta

def run_experiment() -> dict:
    return {"mle_3_of_3": bernoulli_mle(3, 3), "map_beta22": bernoulli_map_beta(3, 3, 2.0, 2.0)}

if __name__ == "__main__":
    print(run_experiment())
