import unittest, math
from code.fundamentals import gd_step, cosine_lr
from code.implementation import AdamW

class TestOptimization(unittest.TestCase):
    def test_adamw_step1_exact_and_convergence(self):
        opt = AdamW([1.0], lr=0.1, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0)
        # At t=1 with g=2.0: m_hat=2.0, v_hat=4.0 -> update = 0.1 * 2.0 / (2.0 + 1e-8) ≈ 0.1
        out = opt.step([2.0])
        self.assertAlmostEqual(out[0], 0.9, places=6)
        for _ in range(200):
            x = opt.params[0]
            opt.step([2.0 * (x - 3.0)])
        self.assertAlmostEqual(opt.params[0], 3.0, places=2)

    def test_cosine_lr(self):
        self.assertAlmostEqual(cosine_lr(0, 10, 0.1, warmup_steps=2), 0.05)
        self.assertAlmostEqual(cosine_lr(10, 10, 0.1, min_lr=0.01), 0.01)
