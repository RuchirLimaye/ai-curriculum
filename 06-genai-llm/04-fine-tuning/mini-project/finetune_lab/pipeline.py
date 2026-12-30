from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class TrainingExample:
    example_id: str
    group_id: str
    prompt: str
    response: str


@dataclass(frozen=True)
class DatasetAudit:
    duplicate_prompts: int
    group_leakage: tuple[str, ...]
    prompt_leakage_count: int

    @property
    def is_clean(self) -> bool:
        return (
            self.duplicate_prompts == 0
            and len(self.group_leakage) == 0
            and self.prompt_leakage_count == 0
        )


@dataclass(frozen=True)
class PromotionDecision:
    promote: bool
    reason: str
    task_delta: float
    safety_delta: float


def should_finetune(*, prompt_solves_it: bool, needs_fresh_facts: bool, has_baseline: bool) -> str:
    if prompt_solves_it:
        return "use_prompting"
    if needs_fresh_facts:
        return "use_rag"
    if not has_baseline:
        return "measure_baseline_first"
    return "run_sft_lora"


def audit_dataset(
    train: Sequence[TrainingExample],
    eval_set: Sequence[TrainingExample],
) -> DatasetAudit:
    seen_prompts: set[str] = set()
    dups = 0
    for ex in train:
        key = ex.prompt.strip().lower()
        if key in seen_prompts:
            dups += 1
        seen_prompts.add(key)

    train_groups = {ex.group_id for ex in train}
    eval_groups = {ex.group_id for ex in eval_set}
    eval_prompts = {ex.prompt.strip().lower() for ex in eval_set}
    return DatasetAudit(
        duplicate_prompts=dups,
        group_leakage=tuple(sorted(train_groups & eval_groups)),
        prompt_leakage_count=len(seen_prompts & eval_prompts),
    )


def mask_assistant_labels(turns: Sequence[tuple[str, Sequence[int]]]) -> list[int]:
    """Return token-level labels masking non-assistant tokens with -100."""
    labels: list[int] = []
    for role, token_ids in turns:
        if role == "assistant":
            labels.extend(token_ids)
        else:
            labels.extend([-100] * len(token_ids))
    return labels


def lora_param_summary(d: int, k: int, r: int, *, num_layers: int = 1) -> dict[str, float]:
    trainable_one = r * k + d * r
    full_one = d * k
    trainable = trainable_one * num_layers
    full = full_one * num_layers
    return {
        "trainable_params": trainable,
        "full_params": full,
        "trainable_pct": round((trainable / full) * 100.0, 4) if full else 0.0,
    }


def evaluate_promotion(
    *,
    baseline_task: float,
    candidate_task: float,
    baseline_safety: float,
    candidate_safety: float,
    min_task_gain: float = 0.03,
) -> PromotionDecision:
    task_delta = candidate_task - baseline_task
    safety_delta = candidate_safety - baseline_safety
    if safety_delta < 0.0:
        return PromotionDecision(
            promote=False,
            reason="rollback: safety/general regression detected",
            task_delta=round(task_delta, 4),
            safety_delta=round(safety_delta, 4),
        )
    if task_delta < min_task_gain:
        return PromotionDecision(
            promote=False,
            reason=f"reject: task gain {task_delta:.3f} < {min_task_gain:.3f}",
            task_delta=round(task_delta, 4),
            safety_delta=round(safety_delta, 4),
        )
    return PromotionDecision(
        promote=True,
        reason="promote: task improved without safety regression",
        task_delta=round(task_delta, 4),
        safety_delta=round(safety_delta, 4),
    )
