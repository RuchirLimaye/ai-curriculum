"""Quest 01 tests: BPE training, encoding, decoding, and compression curve."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import train_bpe, encode_text, decode_tokens
from src.real_tool import CORPUS, measure_compression


class TestTokenizationQuest(unittest.TestCase):
    def test_bpe_learns_frequent_merges_and_roundtrips(self):
        texts = ["low low low low low", "lowest lowest", "newer newer newer newer newer newer"]
        merges = train_bpe(texts, num_merges=5)
        self.assertGreaterEqual(len(merges), 2)
        sample = "lowest newer"
        toks = encode_text(sample, merges)
        self.assertLess(len(toks), len("lowestnewer") + 2)
        self.assertEqual(decode_tokens(toks), sample)

    def test_zero_merges_is_character_level(self):
        merges = train_bpe(["cat"], num_merges=0)
        self.assertEqual(merges, [])
        toks = encode_text("cat", merges)
        self.assertEqual(toks, ["c", "a", "t", "</w>"])

    def test_more_merges_reduces_fertility(self):
        _, ferts = measure_compression(CORPUS, [0, 40, 80])
        self.assertGreater(ferts[0], ferts[1])
        self.assertGreaterEqual(ferts[1], ferts[2])


if __name__ == "__main__":
    unittest.main()
