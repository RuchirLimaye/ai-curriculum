"""Normalisation and cleaning of extracted text."""
from __future__ import annotations

import re
import unicodedata
from collections import Counter

ZERO_WIDTH = re.compile(r"[\u200b-\u200f\u2060\ufeff]")
PAGE_NUMBER = re.compile(r"^\s*(?:page\s*)?\d+(?:\s*(?:of|/)\s*\d+)?\s*$", re.IGNORECASE)
LIST_OR_HEADING = re.compile(r"^\s*(?:#{1,6}\s|[-*+]\s|\d+[.)]\s|\|)")


def normalise(text: str) -> str:
    """Unicode NFKC, remove zero-width chars, de-hyphenate, unwrap hard line breaks, tidy whitespace.

    Blank lines (paragraph breaks), Markdown headings, list items and table rows are preserved.
    """
    text = unicodedata.normalize("NFKC", text)
    text = ZERO_WIDTH.sub("", text).replace("\r\n", "\n").replace("\r", "\n").replace("\t", " ")
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)                       # infor-\nmation -> information
    out_lines: list[str] = []
    for line in text.split("\n"):
        line = re.sub(r" {2,}", " ", line).strip()
        prev = out_lines[-1] if out_lines else ""
        can_join = (
            line and prev
            and not LIST_OR_HEADING.match(line) and not LIST_OR_HEADING.match(prev)
            and not prev.endswith((".", "!", "?", ":", ";"))
        )
        if can_join:
            out_lines[-1] = f"{prev} {line}"                              # hard wrap inside a paragraph
        else:
            out_lines.append(line)
    text = "\n".join(out_lines)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def strip_repeated_lines(pages: list[str], min_ratio: float = 0.6, min_pages: int = 3) -> list[str]:
    """Remove lines repeated on many pages (running headers/footers) and standalone page numbers."""
    def key(line: str) -> str:
        k = line.strip().lower()
        if re.search(r"\bpage\b", k):                                   # "Page 3 of 9" ~ "Page 4 of 9"
            return re.sub(r"\d+", "#", k)
        return k                                                        # body lines must repeat exactly

    counts: Counter[str] = Counter()
    for page in pages:
        counts.update({key(ln) for ln in page.splitlines() if ln.strip()})
    repeated = {k for k, n in counts.items() if len(pages) >= min_pages and n / len(pages) >= min_ratio}
    cleaned = []
    for page in pages:
        lines = [ln for ln in page.splitlines()
                 if not PAGE_NUMBER.match(ln) and key(ln) not in repeated]
        cleaned.append("\n".join(lines))
    return cleaned


def needs_ocr(page_text: str, min_chars: int = 200, min_alpha_ratio: float = 0.5) -> bool:
    """Heuristic: too little text, or mostly non-letters (garbage from a broken text layer)."""
    stripped = re.sub(r"\s", "", page_text)
    if len(stripped) < min_chars:
        return True
    alpha = sum(ch.isalpha() for ch in stripped)
    return alpha / len(stripped) < min_alpha_ratio
