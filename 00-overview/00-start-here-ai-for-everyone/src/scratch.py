"""Scratch helpers for Quest 00: The A -> B Game, PACE workflow, and leakage checks."""
from dataclasses import dataclass


@dataclass
class ABTaskSpec:
    name: str
    input_a: str
    output_b: str
    human_seconds: float
    labeled_examples: int
    actionable: bool


def score_ab_task(spec: ABTaskSpec) -> dict:
    """Evaluate a proposed supervised AI task using The A -> B Game criteria."""
    passes_one_second = 0.0 < spec.human_seconds <= 5.0
    has_enough_data = spec.labeled_examples >= 1000
    is_viable = passes_one_second and has_enough_data and spec.actionable
    reasons = []
    if not passes_one_second:
        reasons.append("Fails ~1-second rule (too complex for single-step A->B).")
    if not has_enough_data:
        reasons.append("Insufficient labeled examples (< 1,000).")
    if not spec.actionable:
        reasons.append("Output B does not drive a concrete decision.")
    return {
        "task": spec.name,
        "viable": is_viable,
        "passes_one_second": passes_one_second,
        "has_enough_data": has_enough_data,
        "actionable": spec.actionable,
        "reasons": reasons,
    }


def check_split_leakage(train_ids: list, val_ids: list, test_ids: list) -> dict:
    """Detect any ID overlap (data leakage) across train, validation, and test splits."""
    train_s, val_s, test_s = set(train_ids), set(val_ids), set(test_ids)
    train_val = sorted(train_s & val_s)
    train_test = sorted(train_s & test_s)
    val_test = sorted(val_s & test_s)
    has_leakage = bool(train_val or train_test or val_test)
    return {
        "has_leakage": has_leakage,
        "train_val_overlap": train_val,
        "train_test_overlap": train_test,
        "val_test_overlap": val_test,
    }


def validate_pace_plan(plan: dict) -> tuple[bool, list[str]]:
    """Verify that a project plan covers all four PACE stages with non-empty entries."""
    required = ("plan", "analyze", "construct", "execute")
    missing = [stage for stage in required if not str(plan.get(stage, "")).strip()]
    return (len(missing) == 0, missing)
