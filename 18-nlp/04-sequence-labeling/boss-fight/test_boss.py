"""Boss Fight verification for Sequence Labeling."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import extract_entities


class TestBossFightNER(unittest.TestCase):
    def test_extract_entities(self):
        tokens = ["Alice", "Bob", "visited", "New", "York", "and", "Google"]
        tags = ["B-PER", "B-PER", "O", "B-LOC", "I-LOC", "O", "B-ORG"]
        try:
            ents = extract_entities(tokens, tags)
        except NotImplementedError:
            self.skipTest("Boss fight NER starter not implemented yet")
        self.assertEqual(ents.get("PER"), ["Alice", "Bob"])
        self.assertEqual(ents.get("LOC"), ["New York"])
        self.assertEqual(ents.get("ORG"), ["Google"])


if __name__ == "__main__":
    unittest.main()
