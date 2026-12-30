import unittest
from code.fundamentals import backoff_cap
from code.implementation import SagaOrchestrator
class TestDistSys(unittest.TestCase):
    def test_backoff_and_saga_rollback(self):
        self.assertEqual(backoff_cap(3, base=1.0, cap=10.0), 8.0)
        events = []
        def ok(): events.append("do1")
        def undo(): events.append("undo1")
        def fail(): raise RuntimeError("boom")
        saga = SagaOrchestrator()
        self.assertFalse(saga.run([(ok, undo), (fail, lambda: None)]))
        self.assertEqual(events, ["do1", "undo1"])
