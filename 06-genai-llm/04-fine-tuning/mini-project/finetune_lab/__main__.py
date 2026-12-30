from __future__ import annotations

import json
import sys

from . import (
    TrainingExample,
    audit_dataset,
    evaluate_promotion,
    lora_param_summary,
    should_finetune,
)


def run_demo() -> None:
    train = [TrainingExample("1", "cust_a", "Classify invoice", '{"cat":"billing"}')]
    eval_set = [TrainingExample("2", "cust_b", "Reset password", '{"cat":"auth"}')]
    audit = audit_dataset(train, eval_set)
    decision = evaluate_promotion(
        baseline_task=0.72,
        candidate_task=0.89,
        baseline_safety=0.96,
        candidate_safety=0.97,
    )
    print(
        json.dumps(
            {
                "decision_ladder": should_finetune(
                    prompt_solves_it=False, needs_fresh_facts=False, has_baseline=True
                ),
                "dataset_clean": audit.is_clean,
                "lora_summary": lora_param_summary(4096, 4096, 16, num_layers=32),
                "promotion": decision.__dict__,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "demo"
    if cmd == "demo":
        run_demo()
    else:
        print(f"Unknown command: {cmd}. Usage: python3 -m finetune_lab [demo]", file=sys.stderr)
        sys.exit(2)
