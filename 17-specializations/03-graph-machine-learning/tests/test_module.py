import unittest
from code.implementation import gcn_aggregate
class TestGraphML(unittest.TestCase):
    def test_gcn_aggregate(self):
        out = gcn_aggregate([[0, 1], [1, 0]], [[1.0, 0.0], [0.0, 2.0]])
        self.assertAlmostEqual(out[0][0], 0.5)
        self.assertAlmostEqual(out[0][1], 1.0)
