import unittest
from solution.selective import evaluate_selective
class TestSelective(unittest.TestCase):
    def test_selective(self):
        out = evaluate_selective([1, 0, 1, 0], [0.95, 0.52, 0.55, 0.05], threshold=0.8)
        self.assertAlmostEqual(out["coverage"], 0.5)
        self.assertAlmostEqual(out["selective_accuracy"], 1.0)
