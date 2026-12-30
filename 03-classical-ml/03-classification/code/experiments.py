from .fundamentals import sigmoid
from .implementation import fit_logistic_1d
if __name__ == "__main__":
    w, b = fit_logistic_1d([-2.0, -1.0, 1.0, 2.0], [0, 0, 1, 1])
    print({"w": round(w, 4), "b": round(b, 4), "p(2)": round(sigmoid(w*2+b), 4)})
