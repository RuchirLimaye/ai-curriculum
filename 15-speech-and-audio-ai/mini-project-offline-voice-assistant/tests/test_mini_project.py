import unittest
from solution.voice_assistant import process_turn
class TestVoiceAssistant(unittest.TestCase):
    def test_turn(self):
        out = process_turn([[0.001, 0.0], [0.2, -0.2]], ["h", "h", "<blk>", "i"])
        self.assertEqual(out["active_chunks"], 1)
        self.assertEqual(out["transcript"], "hi")
