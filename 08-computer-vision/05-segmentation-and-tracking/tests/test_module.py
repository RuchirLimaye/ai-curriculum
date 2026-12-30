import unittest
from code.fundamentals import kalman_1d_step
from code.implementation import greedy_match
class TestSegTrack(unittest.TestCase):
    def test_kalman_and_match(self):
        p, v, var = kalman_1d_step(10.0, 2.0, 1.0, 12.4)
        self.assertTrue(12.0 < p < 12.4)
        self.assertEqual(greedy_match([[0.1, 0.9], [0.8, 0.2]]), [(0, 0), (1, 1)])
