"""Boss Fight verification for Autograd Neuron Arena."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import train_value_neuron


class TestBossFightBackprop(unittest.TestCase):
    def test_value_neuron_mse(self):
        xs = [[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
        ys = [math.tanh(2 * x1 - x2 + 0.5) for x1, x2 in xs]
        try:
            mse = train_value_neuron(xs, ys)
        except NotImplementedError:
            self.skipTest("Boss fight backprop starter not implemented yet")
        self.assertLess(mse, 0.01)


if __name__ == "__main__":
    unittest.main()
