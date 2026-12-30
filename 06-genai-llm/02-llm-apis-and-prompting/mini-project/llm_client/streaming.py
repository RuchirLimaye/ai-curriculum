from __future__ import annotations

import json
from typing import Iterable


def parse_sse_stream(lines: Iterable[str]) -> str:
    """Accumulate text deltas from OpenAI-style SSE lines (`data: {...}`)."""
    parts: list[str] = []
    for raw in lines:
        line = raw.strip()
        if not line or not line.startswith("data:"):
            continue
        payload = line[len("data:") :].strip()
        if payload == "[DONE]":
            break
        try:
            event = json.loads(payload)
        except json.JSONDecodeError:
            continue
        choices = event.get("choices")
        if isinstance(choices, list) and choices:
            delta = choices[0].get("delta", {})
            content = delta.get("content")
            if isinstance(content, str):
                parts.append(content)
    return "".join(parts)
