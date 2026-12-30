import unittest
from code.fundamentals import energy_vad
from code.implementation import cosine_verify
class TestVADSpeaker(unittest.TestCase):
    def test_vad_and_verify(self):
        self.assertEqual(energy_vad([[0.001, 0.0], [0.2, -0.2]], 0.02), [False, True])
        ok, sim = cosine_verify([1.0, 0.0], [1.0, 0.0], 0.75)
        self.assertTrue(ok)
        self.assertAlmostEqual(sim, 1.0)
