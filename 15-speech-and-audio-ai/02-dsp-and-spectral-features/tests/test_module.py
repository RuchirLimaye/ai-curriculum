import unittest, math
from code.fundamentals import hz_to_mel, dft_magnitudes
from code.implementation import pre_emphasis
class TestDSP(unittest.TestCase):
    def test_dft_peak_and_mel(self):
        sig = [math.sin(2 * math.pi * n / 8) for n in range(8)]
        mags = dft_magnitudes(sig)
        self.assertEqual(mags.index(max(mags)), 1)
        self.assertAlmostEqual(hz_to_mel(700.0), 2595.0 * math.log10(2.0), places=4)
        pe = pre_emphasis([1.0, 1.0], 0.97)
        self.assertAlmostEqual(pe[0], 1.0)
        self.assertAlmostEqual(pe[1], 0.03, places=6)
