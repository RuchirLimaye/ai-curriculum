"""Boss Fight verification (passes once starter.py is implemented)."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import ab_test_decision


class TestBossFight(unittest.TestCase):
    def test_ab_test_clear_signal_and_null_noise(self):
        rng = np.random.default_rng(7)
        ctrl = rng.normal(10.0, 2.0, size=60)
        lift = rng.normal(11.5, 2.0, size=60)
        noise = rng.normal(10.0, 2.0, size=60)
        try:
            _, p_sig, rej_sig = ab_test_decision(ctrl, lift)
            _, p_null, rej_null = ab_test_decision(ctrl, noise)
        except NotImplementedError:
            self.skipTest("Boss fight starter not implemented yet")
        self.assertTrue(rej_sig)
        self.assertLess(p_sig, 0.05)
        self.assertFalse(rej_null)
        self.assertGreaterEqual(p_null, 0.05)


if __name__ == "__main__":
    unittest.main()
