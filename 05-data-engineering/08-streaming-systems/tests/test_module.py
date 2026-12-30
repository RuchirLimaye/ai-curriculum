import unittest
from code.fundamentals import PartitionLog
from code.implementation import IdempotentConsumer
class TestStreaming(unittest.TestCase):
    def test_replay_idempotency(self):
        log = PartitionLog()
        log.append("k1", {"event_id": "e1", "val": 10})
        log.append("k1", {"event_id": "e1", "val": 10})
        c = IdempotentConsumer()
        self.assertEqual(c.consume(log), 1)
        self.assertEqual(c.committed_offset, 2)
