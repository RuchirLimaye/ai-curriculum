"""Scratch helpers for Quest 00: Prompt Olympics & Adaptation Decision Tree."""


def choose_adaptation_strategy(
    works_with_prompting: bool,
    needs_fresh_or_private_facts: bool,
    needs_custom_style_or_distillation: bool,
) -> dict:
    """Select Prompting, RAG, Fine-Tuning, or RAG + Fine-Tuning."""
    if works_with_prompting and not needs_fresh_or_private_facts and not needs_custom_style_or_distillation:
        return {"strategy": "prompting", "reason": "Prompting suffices; fastest and cheapest to iterate."}
    if needs_fresh_or_private_facts and needs_custom_style_or_distillation:
        return {
            "strategy": "rag+fine_tuning",
            "reason": "Needs both updatable grounded facts (RAG) and custom behavior/format (Fine-Tuning).",
        }
    if needs_fresh_or_private_facts:
        return {"strategy": "rag", "reason": "Needs fresh, private, or citable external knowledge."}
    if needs_custom_style_or_distillation:
        return {
            "strategy": "fine_tuning",
            "reason": "Needs consistent style/format or small-model latency distillation.",
        }
    return {"strategy": "prompting", "reason": "Default to prompting baseline before heavier adaptation."}


def score_prompt_olympics(
    has_role_and_task: bool,
    has_format_constraints: bool,
    num_few_shot: int,
    has_verification_step: bool,
) -> dict:
    """Score a prompt on the 4-rung Prompt Olympics rubric (0 to 4)."""
    checks = {
        "role_and_task": bool(has_role_and_task),
        "format_constraints": bool(has_format_constraints),
        "few_shot": num_few_shot >= 2,
        "verification_step": bool(has_verification_step),
    }
    score = sum(checks.values())
    tier = "gold" if score == 4 else "silver" if score == 3 else "bronze" if score >= 1 else "unranked"
    return {"score": score, "max_score": 4, "tier": tier, "checks": checks}
