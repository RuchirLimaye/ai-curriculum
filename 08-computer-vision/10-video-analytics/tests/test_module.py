import unittest
from code.fundamentals import frame_budget_ms
from code.implementation import temporal_hysteresis
class TestVideoAnalytics(unittest.TestCase):
    def test_budget_and_hysteresis(self):
        self.assertAlmostEqual(frame_budget_ms(25.0, 4), 10.0)
        self.assertTrue(temporal_hysteresis([False, True, True, False, True], 5, 3))
        self.assertFalse(temporal_hysteresis([True, False, False, False, True], 5, 3))
