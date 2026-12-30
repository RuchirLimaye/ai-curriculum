"""Unit tests for 06-genai-llm/00-genai-for-everyone."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import choose_adaptation_strategy, score_prompt_olympics


class TestGenAIForEveryone(unittest.TestCase):
    def test_decision_tree_branches(self):
        self.assertEqual(choose_adaptation_strategy(True, False, False)["strategy"], "prompting")
        self.assertEqual(choose_adaptation_strategy(False, True, False)["strategy"], "rag")
        self.assertEqual(choose_adaptation_strategy(False, False, True)["strategy"], "fine_tuning")
        self.assertEqual(choose_adaptation_strategy(False, True, True)["strategy"], "rag+fine_tuning")

    def test_prompt_olympics_scoring(self):
        gold = score_prompt_olympics(True, True, 3, True)
        self.assertEqual(gold["score"], 4)
        self.assertEqual(gold["tier"], "gold")

        bronze = score_prompt_olympics(True, False, 0, False)
        self.assertEqual(bronze["score"], 1)
        self.assertEqual(bronze["tier"], "bronze")


if __name__ == "__main__":
    unittest.main()
