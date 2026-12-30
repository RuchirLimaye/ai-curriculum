"""Boss Fight verification for CausalSelfAttention."""
import sys
import unittest
from pathlib import Path
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import CausalSelfAttention


class TestBossFightAttention(unittest.TestCase):
    def test_shape_and_causality(self):
        try:
            attn = CausalSelfAttention(d_model=16, num_heads=4)
        except NotImplementedError:
            self.skipTest("Boss fight attention starter not implemented yet")
        x1 = torch.randn(2, 6, 16)
        x2 = x1.clone()
        x2[:, -1, :] += 10.0  # perturb only the last token
        y1 = attn(x1)
        y2 = attn(x2)
        self.assertEqual(y1.shape, (2, 6, 16))
        self.assertTrue(torch.allclose(y1[:, :-1, :], y2[:, :-1, :], atol=1e-6))


if __name__ == "__main__":
    unittest.main()
