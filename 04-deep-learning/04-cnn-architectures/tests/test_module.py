import unittest
from code.fundamentals import conv2d_output_size
from code.implementation import conv2d_valid

class TestCNN(unittest.TestCase):
    def test_conv2d_and_edges(self):
        self.assertEqual(conv2d_output_size(32, 3, 1, 1), 32)
        self.assertEqual(conv2d_valid([[1, 2, 3], [4, 5, 6], [7, 8, 9]], [[1, 0], [0, 1]]), [[6, 8], [12, 14]])
        self.assertEqual(conv2d_valid([[5.0]], [[2.0]]), [[10.0]])
        with self.assertRaises(ValueError):
            conv2d_valid([[1.0]], [[1.0, 2.0], [3.0, 4.0]])
