"""Boss Fight verification (passes once starter.py is implemented)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import three_stage_chain


class TestBossFight(unittest.TestCase):
    def test_three_stage_chain_matches_finite_diff(self):
        params = dict(x=0.9, w2=-1.1, b2=0.4, w3=1.3, b3=-0.5, y_true=0.8)
        try:
            loss, grads = three_stage_chain(**params)
        except NotImplementedError:
            self.skipTest("Boss fight starter not implemented yet")
        self.assertGreater(loss, 0.0)
        eps = 1e-6
        for key in ["w2", "b2", "w3", "b3"]:
            p_plus = dict(params, **{key: params[key] + eps})
            p_minus = dict(params, **{key: params[key] - eps})
            fd = (three_stage_chain(**p_plus)[0] - three_stage_chain(**p_minus)[0]) / (2.0 * eps)
            self.assertAlmostEqual(grads["d" + key], fd, places=6)


if __name__ == "__main__":
    unittest.main()
