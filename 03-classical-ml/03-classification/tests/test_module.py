import unittest, math
from code.implementation import fit_logistic_1d, knn_predict
from code.fundamentals import sigmoid

class TestClassification(unittest.TestCase):
    def test_logistic_gradient_finite_diff(self):
        xs, ys = [-1.0, 0.5, 2.0], [0, 0, 1]
        w, b, h = 0.4, -0.1, 1e-6
        def nll(ww, bb):
            return -sum(y*math.log(sigmoid(ww*x+bb)) + (1-y)*math.log(1-sigmoid(ww*x+bb)) for x, y in zip(xs, ys)) / len(xs)
        dw_num = (nll(w+h, b) - nll(w-h, b)) / (2*h)
        dw_ana = sum((sigmoid(w*x+b) - y)*x for x, y in zip(xs, ys)) / len(xs)
        self.assertAlmostEqual(dw_ana, dw_num, places=6)

    def test_logistic_and_knn_edge_cases(self):
        w, b = fit_logistic_1d([-2.0, -1.0, 1.0, 2.0], [0, 0, 1, 1])
        self.assertGreater(sigmoid(w * 2.0 + b), 0.9)
        self.assertEqual(knn_predict([([0.0], 0), ([0.1], 0), ([5.0], 1)], [0.05], k=2), 0)
        with self.assertRaises(ValueError):
            knn_predict([([0.0], 0)], [0.0], k=2)
