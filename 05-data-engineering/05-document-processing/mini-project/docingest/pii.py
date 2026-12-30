"""PII detection/redaction with regexes plus validation (Luhn for cards). Use Presidio/NER for names and addresses."""
from __future__ import annotations

import re
from collections import Counter

EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
IPV4 = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")
CARD = re.compile(r"(?<![\w-])(?:\d[ -]?){12,18}\d(?![\w-])")
# Phone: digit run with common separators; validated by digit count; not part of hyphenated ids like ORD-2025-1234567.
PHONE = re.compile(r"(?<![\w-])\+?\d[\d\s().-]{8,16}\d(?![\w-])")


def luhn_valid(number: str) -> bool:
    digits = [int(c) for c in number if c.isdigit()]
    if not 13 <= len(digits) <= 19:
        return False
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def redact_pii(text: str) -> tuple[str, dict[str, int]]:
    """Replace PII with typed placeholders. Order matters: cards before phones (both are digit runs)."""
    counts: Counter[str] = Counter()

    def sub(pattern: re.Pattern[str], label: str, s: str, check=None) -> str:
        def repl(m: re.Match[str]) -> str:
            if check and not check(m.group(0)):
                return m.group(0)
            counts[label] += 1
            return f"[{label}]"
        return pattern.sub(repl, s)

    text = sub(EMAIL, "EMAIL", text)
    text = sub(CARD, "CARD", text, luhn_valid)
    text = sub(IPV4, "IP", text)
    text = sub(PHONE, "PHONE", text, lambda s: 10 <= sum(c.isdigit() for c in s) <= 13)
    return text, dict(counts)
