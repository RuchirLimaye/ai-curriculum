import unittest
from solution.xai_dash import explain_prediction
class TestXAIDash(unittest.TestCase):
    def test_explain(self):
        out = explain_prediction([2.0, -3.0], [3.0, 0.0], [1.0, 1.0])
        self.assertAlmostEqual(out["sum_phis"], 7.0)
        self.assertEqual(out["top_feature"], 0)
