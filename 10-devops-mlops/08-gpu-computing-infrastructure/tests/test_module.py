import unittest
from code.fundamentals import arithmetic_intensity
from code.implementation import roofline_tflops
class TestGPUInfra(unittest.TestCase):
    def test_roofline(self):
        i_decode = arithmetic_intensity(2e9, 2e9)
        self.assertLess(roofline_tflops(989.0, 3.35, i_decode), 10.0)
        self.assertEqual(roofline_tflops(989.0, 3.35, 1000.0), 989.0)
