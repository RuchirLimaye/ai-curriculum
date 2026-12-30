import unittest
from code.fundamentals import q_learning_update
from code.implementation import ppo_clipped_surrogate
class TestRL(unittest.TestCase):
    def test_q_and_ppo(self):
        self.assertAlmostEqual(q_learning_update(0.0, 1.0, 2.0, 0.5, 0.9), 1.4)
        self.assertAlmostEqual(ppo_clipped_surrogate(1.5, 2.0, 0.2), 2.4)
