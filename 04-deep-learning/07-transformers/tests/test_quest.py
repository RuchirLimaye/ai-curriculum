"""Quest 07 tests: Tiny GPT block causality, positional encoding, and TinyShakespeareGPT."""
import sys
from pathlib import Path
import unittest
import numpy as np
import torch

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import tiny_gpt_block_scratch, sinusoidal_positional_encoding
from src.real_tool import TinyShakespeareGPT


class TestTransformersQuest(unittest.TestCase):
    def test_sinusoidal_pe_shape_and_bounds(self):
        pe = sinusoidal_positional_encoding(16, 32)
        self.assertEqual(pe.shape, (16, 32))
        self.assertTrue(np.all(np.abs(pe) <= 1.0))

    def test_scratch_gpt_block_is_strictly_causal(self):
        rng = np.random.default_rng(42)
        B, T, D = 2, 6, 16
        x1 = rng.normal(size=(B, T, D))
        x2 = x1.copy()
        x2[:, -1, :] += 5.0  # perturb only last token

        params = {
            "ln1_g": np.ones(D), "ln1_b": np.zeros(D),
            "ln2_g": np.ones(D), "ln2_b": np.zeros(D),
            "W_q": rng.normal(0, 0.2, size=(D, D)),
            "W_k": rng.normal(0, 0.2, size=(D, D)),
            "W_v": rng.normal(0, 0.2, size=(D, D)),
            "W_o": rng.normal(0, 0.2, size=(D, D)),
            "W_1": rng.normal(0, 0.2, size=(D, 4 * D)),
            "b_1": np.zeros(4 * D),
            "W_2": rng.normal(0, 0.2, size=(4 * D, D)),
            "b_2": np.zeros(D),
        }
        y1 = tiny_gpt_block_scratch(x1, params, num_heads=4)
        y2 = tiny_gpt_block_scratch(x2, params, num_heads=4)
        self.assertEqual(y1.shape, (B, T, D))
        self.assertTrue(np.allclose(y1[:, :-1, :], y2[:, :-1, :], atol=1e-7))

    def test_tiny_shakespeare_gpt_forward_and_generate(self):
        model = TinyShakespeareGPT(vocab_size=20, block_size=16, d_model=32, n_heads=4, n_layers=2)
        xb = torch.randint(0, 20, (2, 10))
        yb = torch.randint(0, 20, (2, 10))
        logits, loss = model(xb, yb)
        self.assertEqual(logits.shape, (2, 10, 20))
        self.assertGreater(float(loss.item()), 0.0)
        out = model.generate(xb[:, :1], max_new_tokens=5)
        self.assertEqual(out.shape, (2, 6))


if __name__ == "__main__":
    unittest.main()
