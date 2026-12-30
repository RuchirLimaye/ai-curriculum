import unittest
from code.implementation import rnn_forward_1d
class TestSeq(unittest.TestCase):
    def test_rnn_forward(self):
        hs = rnn_forward_1d([1.0, 0.0], 0.5, 0.5)
        self.assertEqual(len(hs), 2)
        self.assertAlmostEqual(hs[0], 0.462117157, places=6)
