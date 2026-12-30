import unittest
from code.fundamentals import difference, autocorrelation, smape
from code.implementation import simple_exp_smoothing, detect_rolling_anomalies

class TestTimeSeries(unittest.TestCase):
    def test_diff_and_acf(self):
        self.assertEqual(difference([1.0, 3.0, 6.0]), [2.0, 3.0])
        self.assertAlmostEqual(autocorrelation([1.0, 2.0, 3.0, 4.0], 0), 1.0)
        with self.assertRaises(ValueError):
            autocorrelation([1.0], 1)

    def test_ses_smape_and_anomaly(self):
        preds = simple_exp_smoothing([10.0, 12.0, 14.0], alpha=0.5)
        self.assertAlmostEqual(preds[-1], 12.5)
        self.assertAlmostEqual(smape([0.0], [0.0]), 0.0)
        self.assertEqual(detect_rolling_anomalies([10.0, 10.1, 9.9, 10.0, 10.2, 25.0], window=5, z_thresh=3.0), [5])
