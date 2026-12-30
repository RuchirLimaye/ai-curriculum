from .fundamentals import magnitude_prune
from .implementation import distillation_kl
if __name__ == "__main__":
    print({"pruned_50pct": magnitude_prune([0.01, -0.5, 0.02, 0.8], 0.5), "kd_kl": round(distillation_kl([2.0, 0.5], [1.8, 0.7], T=2.0), 4)})
