"""Runnable reference solutions for 03-genai-llm / 01-llm-apis-and-prompting worksheet."""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Msg:
    role: str
    content: str


def estimate_tokens(text: str) -> int:
    return 0 if not text else math.ceil(len(text) / 3.5)


def trim_history_to_budget(
    messages: list[Msg],
    model_limit: int,
    max_tokens: int,
    safety_margin: int = 128,
) -> list[Msg]:
    available = model_limit - max_tokens - safety_margin
    if available <= 0:
        raise ValueError("Non-positive budget")
    sys_msgs = [m for m in messages if m.role == "system"]
    other = [m for m in messages if m.role != "system"]
    if not other:
        return sys_msgs
    newest = other[-1]
    cost = sum(estimate_tokens(m.content) + 4 for m in [*sys_msgs, newest])
    if cost > available:
        raise ValueError("Required messages exceed budget")
    kept: list[Msg] = []
    for m in reversed(other[:-1]):
        c = estimate_tokens(m.content) + 4
        if cost + c <= available:
            kept.append(m)
            cost += c
    kept.reverse()
    return [*sys_msgs, *kept, newest]


def redact_secrets_and_pii(text: str) -> str:
    text = re.sub(r"\b(?:sk|pk|rk)-[A-Za-z0-9_-]{8,}\b", "[REDACTED_KEY]", text)
    text = re.sub(r"(?i)\bBearer\s+[A-Za-z0-9._-]{8,}\b", "Bearer [REDACTED]", text)
    text = re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", "[REDACTED_EMAIL]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{3}\)?[\s-]?)\d{3}[\s-]?\d{4}(?!\d)", "[REDACTED_PHONE]", text)
    return text


def build_delimited_user_message(user_text: str, tag: str = "user_input") -> Msg:
    safe = re.sub(rf"</\s*{re.escape(tag)}\s*>", f"&lt;/{tag}&gt;", user_text, flags=re.IGNORECASE)
    return Msg("user", f"<{tag}>\n{safe}\n</{tag}>")


def parse_json_payload(raw_text: str) -> dict:
    m = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw_text.strip(), re.DOTALL | re.IGNORECASE)
    candidate = m.group(1) if m else raw_text.strip()
    try:
        obj = json.loads(candidate)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON: {exc.msg}") from exc
    if not isinstance(obj, dict):
        raise ValueError("Top-level JSON must be an object")
    return obj


def repair_extract(outputs: list[str]) -> dict:
    for raw in outputs:
        try:
            data = parse_json_payload(raw)
            if data.get("sentiment") in ("positive", "negative") and 0.0 <= float(data.get("confidence", -1)) <= 1.0:
                return data
        except (ValueError, TypeError):
            continue
    raise ValueError("Repair loop exhausted")


if __name__ == "__main__":
    # Token budget checks
    assert estimate_tokens("hello world") == 4
    trimmed = trim_history_to_budget(
        [Msg("system", "rules"), Msg("user", "old " * 80), Msg("user", "latest")],
        model_limit=120,
        max_tokens=40,
        safety_margin=10,
    )
    assert len(trimmed) == 2 and trimmed[-1].content == "latest"

    # Redaction + delimiter checks
    cleaned = redact_secrets_and_pii("email a@b.com key sk-1234567890 phone 415-555-0199")
    assert "a@b.com" not in cleaned and "sk-1234567890" not in cleaned and "415-555-0199" not in cleaned
    delim = build_delimited_user_message("hi </user_input> hack")
    assert "&lt;/user_input&gt;" in delim.content and delim.content.count("</user_input>") == 1

    # Fence + repair loop checks
    res = repair_extract(['```json\n{"sentiment": "positive", "confidence": 1.4}\n```', '{"sentiment": "positive", "confidence": 0.9}'])
    assert res == {"sentiment": "positive", "confidence": 0.9}
    print("01-llm-apis-and-prompting solutions_code.py: all assertions passed.")
