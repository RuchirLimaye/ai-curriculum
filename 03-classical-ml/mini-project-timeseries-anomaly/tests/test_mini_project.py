import unittest
from solution.pipeline import forecast_and_flag
class TestTSPipeline(unittest.TestCase):
    def test_forecast_and_flag(self):
        out = forecast_and_flag([10.0, 10.1, 9.9, 10.0, 10.2, 25.0], alpha=0.5, window=5, z_thresh=3.0)
        self.assertEqual(out["anomalies"], [5])
        self.assertGreater(out["next_forecast"], 15.0)
