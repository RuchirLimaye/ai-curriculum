"""Runnable reference solutions for 03-genai-llm / 03-fine-tuning worksheet."""
from __future__ import annotations


def lora_param_count(d: int, k: int, r: int) -> tuple[int, int]:
    return r * k + d * r, d * k


def build_assistant_loss_mask(tokens_with_roles: list[tuple[str, str]]) -> list[int]:
    return [1 if role == "assistant" else -100 for role, _tok in tokens_with_roles]


def check_split_hygiene(
    train_records: list[tuple[str, str]],  # (record_id, text)
    eval_records: list[tuple[str, str]],
) -> dict[str, int]:
    seen_texts: set[str] = set()
    train_dups = 0
    for _rid, txt in train_records:
        norm = txt.strip().lower()
        if norm in seen_texts:
            train_dups += 1
        seen_texts.add(norm)

    train_ids = {rid for rid, _ in train_records}
    eval_ids = {rid for rid, _ in eval_records}
    eval_texts = {txt.strip().lower() for _, txt in eval_records}
    return {
        "train_duplicates": train_dups,
        "id_leakage": len(train_ids & eval_ids),
        "text_leakage": len(seen_texts & eval_texts),
    }


def should_promote_model(
    baseline_task: float,
    candidate_task: float,
    baseline_safety: float,
    candidate_safety: float,
    *,
    min_gain: float = 0.03,
) -> bool:
    return (candidate_task - baseline_task) >= min_gain and candidate_safety >= baseline_safety


if __name__ == "__main__":
    trainable, full = lora_param_count(4096, 4096, 16)
    assert trainable == 131072 and full == 16777216

    mask = build_assistant_loss_mask([("system", "S"), ("user", "U"), ("assistant", "A1"), ("assistant", "A2")])
    assert mask == [-100, -100, 1, 1]

    hygiene = check_split_hygiene([("1", "a"), ("1b", "a")], [("2", "a")])
    assert hygiene["train_duplicates"] == 1 and hygiene["text_leakage"] == 1

    assert should_promote_model(0.70, 0.78, 0.95, 0.96)
    assert not should_promote_model(0.70, 0.78, 0.95, 0.90)  # safety regression blocks promotion
    print("03-fine-tuning solutions_code.py: all assertions passed.")
