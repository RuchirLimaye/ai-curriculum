import unittest
from code.fundamentals import real_time_factor
from code.implementation import estimate_mel_frames
class TestTTS(unittest.TestCase):
    def test_rtf_and_frames(self):
        self.assertAlmostEqual(real_time_factor(0.2, 4.0), 0.05)
        self.assertEqual(estimate_mel_frames(1.0, 16000, 160), 100)
