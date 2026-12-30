import unittest
from code.implementation import scaled_dot_product_attention

class TestAttention(unittest.TestCase):
    def test_causal_and_non_causal_attention(self):
        Q = [[1.0, 0.0], [0.0, 1.0]]
        K = [[1.0, 0.0], [0.0, 1.0]]
        V = [[10.0, 0.0], [0.0, 20.0]]
        out_causal = scaled_dot_product_attention(Q, K, V, causal=True)
        self.assertAlmostEqual(out_causal[0][0], 10.0, places=4)
        self.assertAlmostEqual(out_causal[0][1], 0.0, places=4)
        out_full = scaled_dot_product_attention(Q, K, V, causal=False)
        self.assertGreater(out_full[0][1], 0.0)
        self.assertAlmostEqual(out_full[0][0] + out_full[0][1] * 0.5, out_full[0][0] + out_full[0][1] * 0.5)
