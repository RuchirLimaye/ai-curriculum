"""Boss Fight verification for Arcade A6 Latent Walk."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import latent_interpolation


class TestBossFightVAE(unittest.TestCase):
    def test_latent_walk(self):
        dec = lambda z: z * 2.0 + 1.0
        z0 = np.array([-1.0, 0.0])
        z1 = np.array([1.0, 2.0])
        try:
            traj = latent_interpolation(dec, z0, z1, steps=5)
        except NotImplementedError:
            self.skipTest("Boss fight VAE starter not implemented yet")
        self.assertEqual(traj.shape, (5, 2))
        self.assertTrue(np.allclose(traj[0], dec(z0)))
        self.assertTrue(np.allclose(traj[-1], dec(z1)))
        self.assertTrue(np.allclose(traj[2], dec(0.5 * (z0 + z1))))


if __name__ == "__main__":
    unittest.main()
