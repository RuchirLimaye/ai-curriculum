"""Unit tests for 00-overview/00-start-here-ai-for-everyone."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import ABTaskSpec, check_split_leakage, score_ab_task, validate_pace_plan


class TestStartHereQuest(unittest.TestCase):
    def test_ab_task_viable_vs_unviable(self):
        good = ABTaskSpec(
            name="Busbar Counter",
            input_a="factory tray image",
            output_b="integer bar count",
            human_seconds=1.5,
            labeled_examples=2500,
            actionable=True,
        )
        res_good = score_ab_task(good)
        self.assertTrue(res_good["viable"])
        self.assertEqual(res_good["reasons"], [])

        bad = ABTaskSpec(
            name="Write Novel",
            input_a="topic",
            output_b="300-page book",
            human_seconds=36000.0,
            labeled_examples=50,
            actionable=False,
        )
        res_bad = score_ab_task(bad)
        self.assertFalse(res_bad["viable"])
        self.assertEqual(len(res_bad["reasons"]), 3)

    def test_split_leakage_detection(self):
        clean = check_split_leakage([1, 2, 3], [4, 5], [6, 7])
        self.assertFalse(clean["has_leakage"])

        leaky = check_split_leakage([1, 2, 3], [3, 4], [2, 5])
        self.assertTrue(leaky["has_leakage"])
        self.assertEqual(leaky["train_val_overlap"], [3])
        self.assertEqual(leaky["train_test_overlap"], [2])

    def test_pace_plan_validation(self):
        ok, missing = validate_pace_plan({
            "plan": "Define A->B and target MAE <= 0.5",
            "analyze": "Check lighting distribution and duplicates",
            "construct": "Baseline thresholding + CNN",
            "execute": "Deploy and monitor drift",
        })
        self.assertTrue(ok)
        self.assertEqual(missing, [])

        ok_bad, missing_bad = validate_pace_plan({"plan": "Only plan"})
        self.assertFalse(ok_bad)
        self.assertEqual(missing_bad, ["analyze", "construct", "execute"])


if __name__ == "__main__":
    unittest.main()
