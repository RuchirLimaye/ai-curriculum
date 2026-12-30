from .fundamentals import linear_shap_values
from .implementation import partial_dependence_1d
if __name__ == "__main__":
    print({
        "shap": linear_shap_values([2.0, -3.0], [3.0, 0.0], [1.0, 1.0]),
        "pdp": partial_dependence_1d(lambda r: 2.0*r[0] - 3.0*r[1], [[1.0, 1.0], [2.0, 1.0]], 0, [0.0, 1.0, 2.0])
    })
