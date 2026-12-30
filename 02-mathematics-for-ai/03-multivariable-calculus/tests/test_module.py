import unittest
from code.fundamentals import numerical_gradient, numerical_jacobian
from code.implementation import linear_vjp

class TestMultivariableCalc(unittest.TestCase):
    def test_gradient_quadratic(self):
        f = lambda v: v[0]**2 + 3*v[0]*v[1] + 2*v[1]**2
        g = numerical_gradient(f, [1.0, 2.0])
        self.assertAlmostEqual(g[0], 8.0, places=5)
        self.assertAlmostEqual(g[1], 11.0, places=5)

    def test_jacobian(self):
        f = lambda v: [v[0]*v[1], v[0] + v[1]]
        J = numerical_jacobian(f, [2.0, 3.0])
        self.assertAlmostEqual(J[0][0], 3.0, places=5)
        self.assertAlmostEqual(J[0][1], 2.0, places=5)

    def test_linear_vjp_matches_finite_diff(self):
        X = [[1.5, -2.0]]
        dY = [[0.7, -1.2]]
        # f(w00, w01, w10, w11) = sum_j dY[0][j] * (X[0][0]*W[0][j] + X[0][1]*W[1][j])
        def loss_fn(w_flat):
            y0 = X[0][0]*w_flat[0] + X[0][1]*w_flat[2]
            y1 = X[0][0]*w_flat[1] + X[0][1]*w_flat[3]
            return dY[0][0]*y0 + dY[0][1]*y1
        num_dw = numerical_gradient(loss_fn, [0.5, -0.3, 1.5, 0.8])
        _, dW, _ = linear_vjp(X, [[0.5, -0.3], [1.5, 0.8]], dY)
        flat_dw = [dW[0][0], dW[0][1], dW[1][0], dW[1][1]]
        for a, b in zip(flat_dw, num_dw):
            self.assertAlmostEqual(a, b, places=6)
