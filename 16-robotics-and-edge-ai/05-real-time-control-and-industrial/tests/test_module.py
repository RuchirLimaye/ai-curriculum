import unittest
from code.fundamentals import meets_realtime_deadline
from code.implementation import watchdog_ok
class TestIndustrial(unittest.TestCase):
    def test_deadline_and_watchdog(self):
        self.assertTrue(meets_realtime_deadline(2.0, 6.0, 1.0, 10.0))
        self.assertFalse(meets_realtime_deadline(2.0, 8.0, 1.0, 10.0))
        self.assertFalse(watchdog_ok(100, 200, 50))
