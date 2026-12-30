"""Boss Fight verification for Arcade A5 Tiny Shakespeare GPT."""
import sys
import unittest
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.real_tool import TINY_SHAKESPEARE_SAMPLE
from starter import train_tiny_gpt


class TestBossFightTransformers(unittest.TestCase):
    def test_tiny_gpt_loss_and_sample(self):
        try:
            final_loss, sample = train_tiny_gpt(TINY_SHAKESPEARE_SAMPLE)
        except NotImplementedError:
            self.skipTest("Boss fight transformers starter not implemented yet")
        self.assertLess(final_loss, 1.0)
        self.assertGreaterEqual(len(sample), 20)


if __name__ == "__main__":
    unittest.main()
