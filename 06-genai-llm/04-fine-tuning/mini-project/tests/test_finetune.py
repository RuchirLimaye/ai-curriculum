from __future__ import annotations

import unittest

from finetune_lab import (
    TrainingExample,
    audit_dataset,
    evaluate_promotion,
    lora_param_summary,
    mask_assistant_labels,
    should_finetune,
)


class TestFinetuneLab(unittest.TestCase):
    def test_decision_ladder_prefers_prompt_and_rag_first(self) -> None:
        self.assertEqual(
            should_finetune(prompt_solves_it=True, needs_fresh_facts=False, has_baseline=True),
            "use_prompting",
        )
        self.assertEqual(
            should_finetune(prompt_solves_it=False, needs_fresh_facts=True, has_baseline=True),
            "use_rag",
        )
        self.assertEqual(
            should_finetune(prompt_solves_it=False, needs_fresh_facts=False, has_baseline=False),
            "measure_baseline_first",
        )

    def test_audit_catches_duplicates_and_group_leakage(self) -> None:
        train = [
            TrainingExample("1", "g1", "Hello", "Hi"),
            TrainingExample("2", "g1", "hello", "Hi"),
        ]
        eval_set = [TrainingExample("3", "g1", "Other", "Yo")]
        audit = audit_dataset(train, eval_set)
        self.assertFalse(audit.is_clean)
        self.assertEqual(audit.duplicate_prompts, 1)
        self.assertEqual(audit.group_leakage, ("g1",))

    def test_assistant_loss_masking(self) -> None:
        labels = mask_assistant_labels([("system", [1, 2]), ("user", [3, 4]), ("assistant", [5, 6])])
        self.assertEqual(labels, [-100, -100, -100, -100, 5, 6])

    def test_lora_param_summary(self) -> None:
        summary = lora_param_summary(4096, 4096, 16)
        self.assertEqual(summary["trainable_params"], 131072)
        self.assertLess(summary["trainable_pct"], 1.0)

    def test_promotion_blocks_safety_regression(self) -> None:
        bad = evaluate_promotion(
            baseline_task=0.70, candidate_task=0.90, baseline_safety=0.95, candidate_safety=0.88
        )
        self.assertFalse(bad.promote)
        self.assertIn("rollback", bad.reason)

    def test_promotion_succeeds_on_clean_gain(self) -> None:
        good = evaluate_promotion(
            baseline_task=0.70, candidate_task=0.85, baseline_safety=0.95, candidate_safety=0.96
        )
        self.assertTrue(good.promote)


if __name__ == "__main__":
    unittest.main()
