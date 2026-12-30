"""Boss Fight verification for 2D Ring GAN."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import train_2d_gan


class TestBossFightGAN(unittest.TestCase):
    def test_ring_gan_no_collapse(self):
        rng = np.random.default_rng(42)
        theta = rng.uniform(0, 2 * np.pi, size=256)
        real_pts = np.stack([2.0 * np.cos(theta), 2.0 * np.sin(theta)], axis=1).astype(np.float32)
        try:
            samples = train_2d_gan(real_pts, n_samples=200)
        except NotImplementedError:
            self.skipTest("Boss fight GAN starter not implemented yet")
        radii = np.linalg.norm(samples, axis=1)
        self.assertGreaterEqual(float(np.mean(radii)), 1.4)
        self.assertLessEqual(float(np.mean(radii)), 2.6)
        # Check all 4 quadrants have samples
        q1 = np.any((samples[:, 0] > 0) & (samples[:, 1] > 0))
        q2 = np.any((samples[:, 0] < 0) & (samples[:, 1] > 0))
        q3 = np.any((samples[:, 0] < 0) & (samples[:, 1] < 0))
        q4 = np.any((samples[:, 0] > 0) & (samples[:, 1] < 0))
        self.assertTrue(q1 and q2 and q3 and q4)


if __name__ == "__main__":
    unittest.main()
