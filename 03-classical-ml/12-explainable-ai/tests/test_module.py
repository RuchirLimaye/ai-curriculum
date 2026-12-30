import unittest
from code.fundamentals import linear_shap_values, permutation_importance
from code.implementation import partial_dependence_1d

class TestXAI(unittest.TestCase):
    def test_shap_efficiency_and_pdp(self):
        w, x, ex = [2.0, -3.0], [3.0, 0.0], [1.0, 1.0]
        phis = linear_shap_values(w, x, ex)
        self.assertAlmostEqual(sum(phis), (2*3 - 3*0) - (2*1 - 3*1))
        pdp = partial_dependence_1d(lambda r: 2*r[0], [[0.0], [1.0]], 0, [0.0, 2.0])
        self.assertEqual(pdp, [0.0, 4.0])

    def test_perm_importance(self):
        X = [[1.0, 0.0], [0.0, 0.0], [1.0, 1.0], [0.0, 1.0]]
        y = [1, 0, 1, 0]
        acc = lambda XX, yy: sum((1 if r[0] > 0.5 else 0) == t for r, t in zip(XX, yy)) / len(yy)
        self.assertGreater(permutation_importance(acc, X, y, 0), 0.3)
        self.assertAlmostEqual(permutation_importance(acc, X, y, 1), 0.0)
