import unittest
from code.fundamentals import sinusoidal_pe
from code.implementation import transformer_block_params
class TestTransformers(unittest.TestCase):
    def test_pe_and_params(self):
        pe0 = sinusoidal_pe(0, 4)
        self.assertEqual(pe0, [0.0, 1.0, 0.0, 1.0])
        self.assertEqual(transformer_block_params(768), 12 * 768 * 768)

from code.implementation import rope_rotate_pair, gqa_kv_compression_ratio, moe_topk_route
class TestAdvancedTransformers(unittest.TestCase):
    def test_rope_gqa_moe(self):
        rx0, rx1 = rope_rotate_pair(1.0, 0.0, pos=0, dim_idx=0, d_model=64)
        self.assertAlmostEqual(rx0, 1.0)
        self.assertAlmostEqual(rx1, 0.0)
        self.assertEqual(gqa_kv_compression_ratio(32, 8), 4.0)
        routed = moe_topk_route([2.0, 0.1, 1.0, -1.0], k=2)
        self.assertEqual([i for i, _ in routed], [0, 2])
        self.assertAlmostEqual(sum(w for _, w in routed), 1.0)
