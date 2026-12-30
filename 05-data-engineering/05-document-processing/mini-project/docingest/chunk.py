"""Structure-aware chunking: split by Markdown headings, then recursively by paragraphs/sentences/words."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field

from . import CHUNKER_VERSION

HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def approx_tokens(text: str) -> int:
    return max(1, len(text) // 4)                       # about 4 characters per token in English


@dataclass
class Chunk:
    doc_id: str
    ordinal: int
    text: str
    section_path: list[str]
    page: int | None
    metadata: dict = field(default_factory=dict)

    @property
    def chunk_id(self) -> str:
        return f"{self.doc_id}#{self.ordinal}"

    def embedding_text(self, title: str) -> str:
        """Contextual header: title + section path help embeddings disambiguate the chunk."""
        path = " > ".join(self.section_path)
        header = f"{title}" + (f" | {path}" if path else "")
        return f"{header}\n\n{self.text}"


def split_sections(markdown: str, stack: list[tuple[int, str]] | None = None) -> list[tuple[list[str], str]]:
    """Return (heading path, body) for every section.

    `stack` holds (level, title) pairs and is updated in place, so a caller can carry the heading
    context from one page to the next.
    """
    sections: list[tuple[list[str], str]] = []
    path: list[tuple[int, str]] = stack if stack is not None else []
    buf: list[str] = []

    def flush() -> None:
        body = "\n".join(buf).strip()
        if body:
            sections.append(([t for _, t in path], body))
        buf.clear()

    in_code = False
    for line in markdown.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
        m = None if in_code else HEADING.match(line)
        if m:
            flush()
            level, title = len(m.group(1)), m.group(2).strip()
            path[:] = [(lv, t) for lv, t in path if lv < level] + [(level, title)]
        else:
            buf.append(line)
    flush()
    return sections


def _split_units(text: str, max_chars: int) -> list[tuple[str, str]]:
    """Break text into (unit, joiner) pieces no longer than max_chars: paragraphs -> sentences -> words.

    The joiner says how the unit attaches to the previous one: a blank line between paragraphs/list
    items/tables, a space inside a paragraph.
    """
    units: list[tuple[str, str]] = []
    for para in re.split(r"\n\s*\n", text):
        para = para.strip()
        if not para:
            continue
        if len(para) <= max_chars or para.startswith(("|", "```")):
            units.append((para, "\n\n"))                  # keep table blocks / code blocks whole when possible
            continue
        pieces: list[str] = []
        for sent in SENTENCE_END.split(para):
            if len(sent) <= max_chars:
                pieces.append(sent)
            else:
                cur = ""
                for w in sent.split():
                    if cur and len(cur) + 1 + len(w) > max_chars:
                        pieces.append(cur)
                        cur = w
                    else:
                        cur = f"{cur} {w}".strip()
                if cur:
                    pieces.append(cur)
        units.extend((p, "\n\n" if i == 0 else " ") for i, p in enumerate(pieces))
    return units


def recursive_split(text: str, max_chars: int = 1600, overlap_chars: int = 200) -> list[str]:
    units = _split_units(text, max_chars)
    chunks: list[str] = []
    cur = ""
    for u, joiner in units:
        if cur and len(cur) + len(joiner) + len(u) > max_chars:
            chunks.append(cur.strip())
            tail = cur[-overlap_chars:] if overlap_chars else ""
            tail = tail[tail.find(" ") + 1:] if " " in tail else tail   # start overlap at a word boundary
            cur = f"{tail} {u}".strip() if tail and len(tail) + 1 + len(u) <= max_chars else u
        else:
            cur = f"{cur}{joiner}{u}" if cur else u
    if cur.strip():
        chunks.append(cur.strip())
    return chunks


def chunk_document(doc_id: str, pages: list[tuple[int | None, str]], *, max_tokens: int = 400,
                   overlap_tokens: int = 50, min_tokens: int = 30) -> list[Chunk]:
    max_chars, overlap_chars, min_chars = max_tokens * 4, overlap_tokens * 4, min_tokens * 4
    raw: list[tuple[list[str], int | None, str]] = []
    stack: list[tuple[int, str]] = []                  # heading context carried across pages
    for page_no, text in pages:
        for path, body in split_sections(text, stack):
            for piece in recursive_split(body, max_chars, overlap_chars):
                raw.append((path, page_no, piece))

    merged: list[tuple[list[str], int | None, str]] = []
    for path, page, text in raw:                         # merge tiny chunks with the previous one in the same section
        if merged and len(text) < min_chars and merged[-1][0] == path and len(merged[-1][2]) + len(text) + 2 <= max_chars:
            p, pg, t = merged[-1]
            merged[-1] = (p, pg, f"{t}\n\n{text}")
        else:
            merged.append((path, page, text))

    chunks = []
    for i, (path, page, text) in enumerate(merged):
        chunks.append(Chunk(doc_id, i, text, path, page, {
            "tokens": approx_tokens(text),
            "chunker_version": CHUNKER_VERSION,
            "text_hash": hashlib.sha256(text.encode()).hexdigest()[:16],
        }))
    return chunks
