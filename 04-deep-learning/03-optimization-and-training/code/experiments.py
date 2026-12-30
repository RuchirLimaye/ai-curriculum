from .fundamentals import he_std
from .implementation import layernorm, rmsnorm
if __name__ == "__main__":
    print({"he_std_512": he_std(512), "ln": layernorm([1.0,2.0,3.0]), "rn": rmsnorm([1.0,2.0,3.0])})
