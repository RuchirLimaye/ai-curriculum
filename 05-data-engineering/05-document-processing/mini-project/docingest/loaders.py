"""Loaders: detect type by content and convert each format to (title, [(page_number, markdown_text)])."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from bs4 import BeautifulSoup

from .clean import needs_ocr, normalise, strip_repeated_lines

MAX_BYTES = 50 * 1024 * 1024
BINARY_EXTENSIONS = {".pdf", ".docx", ".pptx", ".xlsx"}
HEADING_LIKE = re.compile(r"^[A-Z][\w'&/-]*(?: [\w'&/-]+){0,6}$")


def promote_headings(page_text: str, doc_title: str | None = None) -> str:
    """PDF text has no markup: turn short title-like lines (no final punctuation) into Markdown headings."""
    out = []
    for line in page_text.splitlines():
        s = line.strip()
        if s and len(s) <= 60 and HEADING_LIKE.match(s) and not s.endswith((".", ",", ":", ";")):
            out.append(("# " if doc_title and s == doc_title else "## ") + s)
            out.append("")
        else:
            out.append(line)
    return "\n".join(out)


class UnsupportedDocument(Exception):
    pass


@dataclass
class ParsedDocument:
    source_uri: str
    title: str
    doc_type: str
    pages: list[tuple[int | None, str]]               # (page number or None, normalised markdown)
    warnings: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n\n".join(t for _, t in self.pages)


def detect_type(path: Path) -> str:
    """Use magic bytes first, extension second: never trust the extension alone."""
    with path.open("rb") as f:
        head = f.read(512)
    if head.startswith(b"%PDF-"):
        return "pdf"
    if head.startswith(b"PK\x03\x04"):
        return "office-zip"
    if path.suffix.lower() in BINARY_EXTENSIONS:
        return "mismatch"                                  # claims to be PDF/Office but the bytes disagree
    lower = head.lower()
    if b"<html" in lower or b"<!doctype html" in lower:
        return "html"
    if path.suffix.lower() in {".md", ".markdown"}:
        return "markdown"
    try:
        head.decode("utf-8")
    except UnicodeDecodeError:
        return "binary"
    return "text"


def _title_from_markdown(md: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+)$", md, re.MULTILINE)
    if m:
        return m.group(1).strip()
    first = next((ln.strip() for ln in md.splitlines() if ln.strip()), "")
    return first[:120] or fallback


def html_to_markdown(html: str) -> tuple[str, str]:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "noscript", "iframe"]):
        tag.decompose()
    root = soup.find("main") or soup.find("article") or soup.body or soup
    blocks: list[str] = []
    for el in root.find_all(["h1", "h2", "h3", "h4", "p", "li", "pre", "tr"]):
        text = " ".join(el.get_text(" ", strip=True).split())
        text = re.sub(r"\s+([,.;:!?])", r"\1", text)
        if not text:
            continue
        if el.name in {"h1", "h2", "h3", "h4"}:
            blocks.append("#" * int(el.name[1]) + " " + text)
        elif el.name == "li":
            blocks.append(f"- {text}")
        elif el.name == "pre":
            blocks.append(f"```\n{el.get_text()}\n```")
        elif el.name == "tr":
            cells = [" ".join(c.get_text(" ", strip=True).split()) for c in el.find_all(["th", "td"])]
            blocks.append("| " + " | ".join(cells) + " |")
        elif not el.find_parent(["li", "tr"]):
            blocks.append(text)
    md = "\n\n".join(blocks)
    md = re.sub(r"(\|[^\n]*\|)\n\n(?=\|)", r"\1\n", md)                 # keep table rows together
    return (title or _title_from_markdown(md, "untitled")), md


def load(path: str | Path) -> ParsedDocument:
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise UnsupportedDocument(f"{path} is larger than {MAX_BYTES} bytes")
    kind = detect_type(path)
    uri = str(path)

    if kind == "pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(path))
        raw_pages = [(p.extract_text() or "") for p in reader.pages]
        cleaned = strip_repeated_lines(raw_pages)
        warnings = [f"page {i + 1}: little or no text layer (needs OCR)" for i, t in enumerate(cleaned) if needs_ocr(t)]
        meta_title = (reader.metadata.title if reader.metadata else None) or ""
        pages = [(i + 1, normalise(promote_headings(t, meta_title))) for i, t in enumerate(cleaned)]
        title = meta_title or _title_from_markdown(pages[0][1] if pages else "", path.stem)
        return ParsedDocument(uri, title, "pdf", pages, warnings)

    if kind == "html":
        title, md = html_to_markdown(path.read_text(encoding="utf-8", errors="replace"))
        return ParsedDocument(uri, title, "html", [(None, normalise(md))])

    if kind in {"markdown", "text"}:
        text = normalise(path.read_text(encoding="utf-8", errors="replace"))
        return ParsedDocument(uri, _title_from_markdown(text, path.stem), kind, [(None, text)])

    raise UnsupportedDocument(f"{path}: unsupported type {kind!r}")
