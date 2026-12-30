"""Boss Fight verification (passes once starter.py is implemented)."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import analyze_critical_points


class TestBossFight(unittest.TestCase):
    def test_classifies_critical_and_non_critical_points(self):
        # f(x, y) = x^3 - 3x + y^2 has:
        #   grad = (3x^2 - 3, 2y) -> critical at (1, 0) [min] and (-1, 0) [saddle]
        #   (2, 1) is non-critical even though Hessian diag(12, 2) > 0
        f = lambda xy: xy[0] ** 3 - 3.0 * xy[0] + xy[1] ** 2
        pts = [np.array([1.0, 0.0]), np.array([-1.0, 0.0]), np.array([2.0, 1.0])]
        try:
            labels = analyze_critical_points(f, pts)
        except NotImplementedError:
            self.skipTest("Boss fight starter not implemented yet")
        self.assertEqual(labels, ["minimum", "saddle", "non-critical"])


if __name__ == "__main__":
    unittest.main()
