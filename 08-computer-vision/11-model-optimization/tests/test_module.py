import unittest
from code.fundamentals import symmetric_int8_quantize
from code.implementation import dequantize_int8
class TestModelOpt(unittest.TestCase):
    def test_int8_roundtrip(self):
        qs, s = symmetric_int8_quantize([0.0, 6.35, -12.7])
        dq = dequantize_int8(qs, s)
        self.assertAlmostEqual(dq[2], -12.7, places=1)
