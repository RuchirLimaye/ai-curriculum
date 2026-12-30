import unittest
from code.fundamentals import expected_calibration_error
from code.implementation import selective_predict, conformal_quantile

class TestCalibration(unittest.TestCase):
    def test_ece_selective_and_conformal(self):
        self.assertAlmostEqual(expected_calibration_error([1, 0], [1.0, 0.0], n_bins=5), 0.0)
        self.assertAlmostEqual(expected_calibration_error([1, 0], [0.9, 0.9], n_bins=10), 0.4)
        self.assertEqual(selective_predict([0.9, 0.55, 0.1], 0.8), [1, None, 0])
        self.assertEqual(conformal_quantile([0.1, 0.2, 0.3, 0.4, 0.8], 0.1), 0.8)
