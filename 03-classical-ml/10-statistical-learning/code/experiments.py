from .fundamentals import hoeffding_bound
from .implementation import min_samples_for_epsilon
if __name__ == "__main__":
    eps = hoeffding_bound(100, 1000, 0.05)
    print({"eps": round(eps, 4), "min_n": min_samples_for_epsilon(100, eps, 0.05)})
