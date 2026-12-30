"""Boss Fight 11 verification."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import load_hourly_taxi_series
from starter import forecast_and_rmse


class TestBossFight11(unittest.TestCase):
    def test_beats_naive_persistence(self):
        series = load_hourly_taxi_series()
        try:
            model_rmse, naive_rmse = forecast_and_rmse(series)
        except NotImplementedError:
            self.skipTest("Boss fight 11 starter not implemented yet")
        self.assertLess(model_rmse, naive_rmse)


if __name__ == "__main__":
    unittest.main()
