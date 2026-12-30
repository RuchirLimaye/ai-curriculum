"""Quest 09 tests: DDP all-reduce equivalence and ZeRO-1/2/3 memory formulas."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import all_reduce_mean, zero_memory_gb
from src.real_tool import simulate_ddp_pytorch


class TestDistributedQuest(unittest.TestCase):
    def test_ddp_pytorch_equals_single_gpu_full_batch(self):
        rng = np.random.default_rng(7)
        X = rng.normal(size=(32, 4))
        y = rng.normal(size=(32, 1))
        ref_g, ddp_g = simulate_ddp_pytorch(X, y, num_ranks=4)
        for rg, dg in zip(ref_g, ddp_g):
            self.assertTrue(np.allclose(rg, dg, atol=1e-7))

    def test_all_reduce_mean_scratch(self):
        g0 = [np.array([1.0, 3.0])]
        g1 = [np.array([3.0, 5.0])]
        out = all_reduce_mean([g0, g1])
        self.assertTrue(np.allclose(out[0], [2.0, 4.0]))

    def test_zero_memory_scaling(self):
        ddp = zero_memory_gb(7.0, 8, stage=0)
        z1 = zero_memory_gb(7.0, 8, stage=1)
        z2 = zero_memory_gb(7.0, 8, stage=2)
        z3 = zero_memory_gb(7.0, 8, stage=3)
        self.assertAlmostEqual(ddp["total_gb"], 112.0)
        self.assertAlmostEqual(z1["total_gb"], 38.5)
        self.assertAlmostEqual(z2["total_gb"], 26.25)
        self.assertAlmostEqual(z3["total_gb"], 14.0)


if __name__ == "__main__":
    unittest.main()
