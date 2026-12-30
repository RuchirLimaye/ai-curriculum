import unittest
from code.fundamentals import mse
from code.implementation import fit_linear_gd

class TestRegression(unittest.TestCase):
    def test_ridge_gradient_finite_diff(self):
        xs, ys, l2 = [1.0, 2.0, 3.0], [2.5, 4.0, 7.5], 0.3
        w, b, h = 0.8, 0.2, 1e-6
        loss = lambda ww, bb: mse(ys, [ww*x+bb for x in xs]) + l2*(ww**2)
        dw_num = (loss(w+h, b) - loss(w-h, b)) / (2*h)
        db_num = (loss(w, b+h) - loss(w, b-h)) / (2*h)
        dw_ana = sum(2*((w*x+b)-y)*x for x, y in zip(xs, ys))/len(xs) + 2*l2*w
        db_ana = sum(2*((w*x+b)-y) for x, y in zip(xs, ys))/len(xs)
        self.assertAlmostEqual(dw_ana, dw_num, places=6)
        self.assertAlmostEqual(db_ana, db_num, places=6)

    def test_fit_line_and_empty(self):
        xs, ys = [0.0, 1.0, 2.0, 3.0], [1.0, 3.0, 5.0, 7.0]
        w, b = fit_linear_gd(xs, ys, lr=0.05, epochs=500)
        self.assertAlmostEqual(w, 2.0, places=2)
        self.assertAlmostEqual(b, 1.0, places=2)
        with self.assertRaises(ValueError):
            fit_linear_gd([], [])
