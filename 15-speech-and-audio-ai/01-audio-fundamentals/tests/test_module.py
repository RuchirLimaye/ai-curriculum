import unittest
from code.fundamentals import nyquist_frequency, pcm16_quantize
from code.implementation import check_aliasing, pcm_bitrate_bps
class TestAudioFund(unittest.TestCase):
    def test_nyquist_and_pcm(self):
        self.assertEqual(nyquist_frequency(16000), 8000.0)
        self.assertTrue(check_aliasing(8500, 16000))
        self.assertEqual(pcm16_quantize([0.0, 1.0]), [0, 32767])
        self.assertEqual(pcm_bitrate_bps(16000, 16, 1), 256000)
