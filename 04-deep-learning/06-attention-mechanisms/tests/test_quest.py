"""Quest 06 tests: SDPA, causal masking, MHA, and PyTorch SDPA agreement."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import scaled_dot_product_attention, multi_head_attention_scratch
from src.real_tool import torch_sdpa


class TestAttentionQuest(unittest.TestCase):
    def test_sdpa_matches_pytorch_bidirectional_and_causal(self):
        rng = np.random.default_rng(17)
        Q = rng.normal(size=(2, 4, 6, 8))
        K = rng.normal(size=(2, 4, 6, 8))
        V = rng.normal(size=(2, 4, 6, 8))

        for is_causal in (False, True):
            out_s, weights = scaled_dot_product_attention(Q, K, V, is_causal=is_causal)
            out_t = torch_sdpa(Q, K, V, is_causal=is_causal)
            self.assertTrue(np.allclose(out_s, out_t, atol=1e-6))
            self.assertTrue(np.allclose(weights.sum(axis=-1), 1.0, atol=1e-6))
            if is_causal:
                upper = np.triu(weights[0, 0], k=1)
                self.assertTrue(np.allclose(upper, 0.0, atol=1e-9))

    def test_multi_head_attention_shape(self):
        rng = np.random.default_rng(5)
        x = rng.normal(size=(2, 5, 16))
        W_q = rng.normal(size=(16, 16))
        W_k = rng.normal(size=(16, 16))
        W_v = rng.normal(size=(16, 16))
        W_o = rng.normal(size=(16, 16))
        out = multi_head_attention_scratch(x, W_q, W_k, W_v, W_o, num_heads=4, is_causal=True)
        self.assertEqual(out.shape, (2, 5, 16))


if __name__ == "__main__":
    unittest.main()
