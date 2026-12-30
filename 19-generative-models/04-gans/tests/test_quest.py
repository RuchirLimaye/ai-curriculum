"""Quest 04 tests: optimal discriminator, JSD, and PyTorch 2D Ring GAN."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import optimal_discriminator, discriminator_loss, generator_loss, jensen_shannon_divergence
from src.real_tool import train_ring_gan


class TestGANQuest(unittest.TestCase):
    def test_optimal_discriminator_and_jsd(self):
        p = np.array([0.5, 0.5])
        d_star = optimal_discriminator(p, p)
        self.assertTrue(np.allclose(d_star, [0.5, 0.5]))
        self.assertAlmostEqual(jensen_shannon_divergence(p, p), 0.0, places=6)
        self.assertAlmostEqual(discriminator_loss(d_star, d_star), np.log(4.0), places=5)

    def test_non_saturating_loss_finite(self):
        loss = generator_loss(np.array([0.01, 0.02]), non_saturating=True)
        self.assertGreater(loss, 3.0)

    def test_ring_gan_produces_ring_radii(self):
        samples, _, _ = train_ring_gan(steps=250, mode_collapse=False)
        radii = np.linalg.norm(samples, axis=1)
        self.assertGreater(float(np.mean(radii)), 1.0)
        self.assertLess(float(np.mean(radii)), 3.0)


if __name__ == "__main__":
    unittest.main()
