import unittest
from code.implementation import check_softmax_ce_grad
class TestBackprop(unittest.TestCase):
    def test_grad_check(self):
        err = check_softmax_ce_grad([1.2, -0.5, 0.3], 1)
        self.assertLess(err, 1e-7)
