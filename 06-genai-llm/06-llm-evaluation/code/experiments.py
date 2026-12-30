from .fundamentals import cohen_kappa
from .implementation import position_debiased_verdict
if __name__ == "__main__":
    print({"kappa": cohen_kappa([1,0,1,0], [1,0,1,0]), "verdict": position_debiased_verdict("A", "B")})
