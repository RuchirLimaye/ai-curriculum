import unittest
from code.fundamentals import raw_frame_bytes
from code.implementation import stream_bandwidth_mbps
class TestEdgeDeepStream(unittest.TestCase):
    def test_bandwidth(self):
        self.assertEqual(raw_frame_bytes(1920, 1080, 3), 6220800)
        self.assertGreater(stream_bandwidth_mbps(1920, 1080, 30.0, 1), 170.0)
