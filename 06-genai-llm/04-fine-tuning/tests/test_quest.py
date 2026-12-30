"""Unit tests for 06-genai-llm/04-fine-tuning."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import LoRALinear, lora_param_counts


class TestFineTuningQuest(unittest.TestCase):
    def test_param_counts_reduction(self):
        stats = lora_param_counts(d_in=512, d_out=512, rank=8)
        self.assertEqual(stats["full_params"], 262144)
        self.assertEqual(stats["lora_params"], 8192)
        self.assertAlmostEqual(stats["compression_ratio"], 32.0)

    def test_lora_starts_identical_to_base_and_merges_exactly(self):
        rng = np.random.default_rng(7)
        W0 = rng.normal(size=(6, 8))
        x = rng.normal(size=(5, 8))
        layer = LoRALinear(W0, rank=2, alpha=4.0, seed=7)

        # At step 0, B=0 so LoRA output == base output
        self.assertTrue(np.allclose(layer.forward(x), x @ W0.T))

        # Train a few steps toward a target
        target = x @ (W0 + 0.1).T
        for _ in range(10):
            pred = layer.forward(x)
            grad_out = 2.0 * (pred - target) / len(x)
            layer.step(x, grad_out, lr=0.05)

        # W0 must remain frozen
        self.assertTrue(np.allclose(layer.W0, W0))

        # Merged weight forward pass must match unmerged LoRA forward pass
        W_merged = layer.merge_weights()
        self.assertTrue(np.allclose(layer.forward(x), x @ W_merged.T, atol=1e-10))


if __name__ == "__main__":
    unittest.main()
