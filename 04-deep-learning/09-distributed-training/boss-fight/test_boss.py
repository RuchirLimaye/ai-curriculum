"""Boss Fight verification for Multi-Rank DDP Simulator."""
import sys
import unittest
from pathlib import Path
import torch
import torch.nn as nn

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import ddp_train_step


class TestBossFightDistributed(unittest.TestCase):
    def test_ddp_step_syncs_replicas(self):
        torch.manual_seed(0)
        X = torch.randn(16, 4)
        y = torch.randn(16, 1)
        def make_model():
            return nn.Linear(4, 1)
        try:
            states = ddp_train_step(make_model, X, y, num_ranks=4, lr=0.05)
        except NotImplementedError:
            self.skipTest("Boss fight distributed starter not implemented yet")
        self.assertEqual(len(states), 4)
        for s in states[1:]:
            for k in states[0]:
                self.assertTrue(torch.allclose(states[0][k], s[k], atol=1e-6))


if __name__ == "__main__":
    unittest.main()
