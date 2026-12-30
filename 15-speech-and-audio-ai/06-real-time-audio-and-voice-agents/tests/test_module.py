import unittest
from code.fundamentals import AudioRingBuffer
from code.implementation import voice_turn_latency_ms
class TestRealtimeVoice(unittest.TestCase):
    def test_ring_buffer_and_latency(self):
        rb = AudioRingBuffer(2)
        rb.push([0.1]); rb.push([0.2]); rb.push([0.3])
        self.assertEqual(rb.dropped, 1)
        self.assertEqual(rb.pop_all(), [[0.2], [0.3]])
        self.assertEqual(voice_turn_latency_ms(200, 80, 180, 90), 550)
