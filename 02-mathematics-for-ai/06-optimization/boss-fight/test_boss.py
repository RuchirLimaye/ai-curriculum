"""Boss Fight verification (passes once starter.py is implemented)."""
import unittest
import numpy as np
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import minimize_rosenbrock


class TestBossFight(unittest.TestCase):
    def test_finds_rosenbrock_minimum(self):
        try:
            sol = minimize_rosenbrock(np.array([-1.2, 1.0]))
        except NotImplementedError:
            self.skipTest("Boss fight starter not implemented yet")
        self.assertTrue(np.allclose(sol, [1.0, 1.0], atol=1e-2))


if __name__ == "__main__":
    unittest.main()
