"""Experiment: Verify Gibbs inequality D_KL(p || q) >= 0."""
from .fundamentals import kl_divergence

def run_experiment() -> dict:
    p = [0.5, 0.5]
    q = [0.9, 0.1]
    return {"kl_pq": round(kl_divergence(p, q), 6), "kl_pp": round(kl_divergence(p, p), 6)}

if __name__ == "__main__":
    print(run_experiment())
