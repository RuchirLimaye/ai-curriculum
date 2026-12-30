"""Boss Fight verification for MDPs & GridWorld."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import compute_returns_per_step


class TestBossFightMDP(unittest.TestCase):
    def test_returns_per_step(self):
        try:
            gs = compute_returns_per_step([-1.0, -1.0, 10.0], gamma=0.9)
        except NotImplementedError:
            self.skipTest("Boss fight MDP starter not implemented yet")
        self.assertEqual(len(gs), 3)
        self.assertAlmostEqual(gs[0], 6.2, places=5)
        self.assertAlmostEqual(gs[1], 8.0, places=5)
        self.assertAlmostEqual(gs[2], 10.0, places=5)


if __name__ == "__main__":
    unittest.main()
