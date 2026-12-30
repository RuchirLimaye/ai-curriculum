from __future__ import annotations

import math
from typing import Sequence

from .models import Message


class ContextBudgetError(ValueError):
    """Raised when required system + latest user message exceed model window."""


def estimate_tokens(text: str) -> int:
    """Conservative offline token estimator (~3.5 chars/token + per-message overhead)."""
    if not text:
        return 0
    return math.ceil(len(text) / 3.5)


def message_tokens(message: Message) -> int:
    return estimate_tokens(message.content) + 4


def trim_history_to_budget(
    messages: Sequence[Message],
    *,
    model_limit: int,
    max_tokens: int,
    safety_margin: int = 128,
) -> tuple[Message, ...]:
    """Keep system prompt(s) and the newest user message; drop oldest middle turns if over budget."""
    if not messages:
        return ()

    available = model_limit - max_tokens - safety_margin
    if available <= 0:
        raise ContextBudgetError("Non-positive token budget after reserving max_tokens and margin")

    system_msgs = [m for m in messages if m.role == "system"]
    non_system = [m for m in messages if m.role != "system"]

    if not non_system:
        total = sum(message_tokens(m) for m in system_msgs)
        if total > available:
            raise ContextBudgetError("System prompt alone exceeds available token budget")
        return tuple(system_msgs)

    newest = non_system[-1]
    middle = non_system[:-1]

    fixed_cost = sum(message_tokens(m) for m in system_msgs) + message_tokens(newest)
    if fixed_cost > available:
        raise ContextBudgetError(
            f"Required messages ({fixed_cost} tok) exceed available budget ({available} tok)"
        )

    kept_middle: list[Message] = []
    running = fixed_cost
    for msg in reversed(middle):
        cost = message_tokens(msg)
        if running + cost <= available:
            kept_middle.append(msg)
            running += cost

    kept_middle.reverse()
    return tuple([*system_msgs, *kept_middle, newest])
