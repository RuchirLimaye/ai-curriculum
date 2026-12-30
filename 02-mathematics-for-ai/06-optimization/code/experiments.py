"""Experiment: AdamW minimizing f(x) = (x - 3)^2."""
from .implementation import AdamW

def run_experiment() -> dict:
    opt = AdamW([0.0], lr=0.2, weight_decay=0.0)
    for _ in range(100):
        x = opt.params[0]
        opt.step([2.0 * (x - 3.0)])
    return {"final_x": round(opt.params[0], 4)}

if __name__ == "__main__":
    print(run_experiment())
