from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from docingest.chunk import approx_tokens, chunk_document, recursive_split, split_sections
from docingest.clean import needs_ocr, normalise, strip_repeated_lines
from docingest.dedup import jaccard, near_duplicates, text_fingerprint
from docingest.index import ChunkStore
from docingest.loaders import UnsupportedDocument, detect_type, html_to_markdown, load
from docingest.pii import luhn_valid, redact_pii
from make_samples import make_samples


@pytest.fixture
def docs(tmp_path: Path) -> Path:
    return make_samples(tmp_path / "docs")


# ---------- clean ----------
def test_normalise_fixes_common_extraction_artifacts():
    raw = "Infor-\nmation is\nwrapped here\u200b.\n\n\n\n## Heading\n- item one\n- item two\nﬁnal   words."
    out = normalise(raw)
    assert "Information is wrapped here." in out
    assert "\n\n## Heading\n- item one\n- item two\n" in out
    assert "final words." in out and "\u200b" not in out and "\n\n\n" not in out


def test_strip_repeated_lines_removes_headers_footers_and_page_numbers():
    pages = [f"ACME Confidential\nBody text {i} unique.\nPage {i} of 4" for i in range(1, 5)]
    pages.append("ACME Confidential\nLast page body.\n5")
    cleaned = strip_repeated_lines(pages)
    assert cleaned[0] == "Body text 1 unique."
    assert cleaned[4] == "Last page body."


def test_needs_ocr_heuristic():
    assert needs_ocr("")
    assert needs_ocr("12 34 56 ## %% " * 30)
    assert not needs_ocr("This page has a proper text layer with real words. " * 10)


# ---------- loaders ----------
def test_detect_type_uses_content(docs: Path):
    assert detect_type(docs / "warranty.pdf") == "pdf"
    assert detect_type(docs / "shipping.html") == "html"
    assert detect_type(docs / "refund_policy.md") == "markdown"
    assert detect_type(docs / "fake.pdf") == "mismatch"
    with pytest.raises(UnsupportedDocument):
        load(docs / "fake.pdf")


def test_html_to_markdown_keeps_structure_and_drops_boilerplate(docs: Path):
    title, md = html_to_markdown((docs / "shipping.html").read_text())
    assert title == "Shipping Information"
    assert "## Delivery times" in md and "- A tracking number" in md
    assert "| Region | Standard | Express |\n| Domestic |" in md
    assert "Copyright" not in md and "trackVisitor" not in md and "Shop" not in md.split("\n")[0][:5]


def test_pdf_loader_pages_headings_and_header_removal(docs: Path):
    doc = load(docs / "warranty.pdf")
    assert doc.title == "Warranty Terms" and [p for p, _ in doc.pages] == [1, 2, 3]
    assert "## Coverage" in doc.pages[0][1] and "## Claims" in doc.pages[1][1]
    assert "Internal Use Only" not in doc.text and "Page 1 of 3" not in doc.text
    assert doc.warnings                                     # short pages are flagged as possible OCR candidates


# ---------- chunking ----------
def test_split_sections_builds_heading_paths():
    md = "# Policy\nintro\n## Refunds\nr text\n### Exceptions\ne text\n## Shipping\ns text"
    assert split_sections(md) == [(["Policy"], "intro"), (["Policy", "Refunds"], "r text"),
                                  (["Policy", "Refunds", "Exceptions"], "e text"), (["Policy", "Shipping"], "s text")]


def test_recursive_split_respects_limit_and_overlaps():
    text = " ".join(f"Sentence number {i} talks about topic {i % 7}." for i in range(200))
    chunks = recursive_split(text, max_chars=400, overlap_chars=80)
    assert len(chunks) > 5 and all(len(c) <= 400 for c in chunks)
    assert chunks[1].split()[0] in chunks[0]                 # next chunk starts inside the previous one's tail


def test_tables_are_not_split_and_tiny_chunks_are_merged():
    table = "\n".join(["| a | b |"] + [f"| {i} | {i * i} |" for i in range(10)])
    pages = [(None, f"# T\n\n{table}\n\nok.\n\nfine.")]
    chunks = chunk_document("d", pages, max_tokens=200, min_tokens=30)
    assert len(chunks) == 1 and table in chunks[0].text
    assert chunks[0].embedding_text("Doc").startswith("Doc | T\n\n")


def test_chunk_metadata_and_page_numbers(docs: Path):
    doc = load(docs / "warranty.pdf")
    chunks = chunk_document("w", doc.pages, max_tokens=100)
    assert [c.page for c in chunks] == sorted(c.page for c in chunks)
    assert chunks[-1].section_path == ["Warranty Terms", "Extended warranty"]   # heading carried across pages
    assert all(c.metadata["tokens"] == approx_tokens(c.text) for c in chunks)


# ---------- PII ----------
def test_luhn():
    assert luhn_valid("4111 1111 1111 1111") and luhn_valid("5500-0000-0000-0004")
    assert not luhn_valid("4111 1111 1111 1112") and not luhn_valid("1234")


def test_redact_pii_types_and_false_positive_guards(docs: Path):
    text, counts = redact_pii((docs / "support_notes.txt").read_text())
    assert counts == {"EMAIL": 1, "PHONE": 1, "CARD": 1, "IP": 1}
    assert "ORD-2025-1234567" in text                     # order ids are not phone numbers
    assert "4111" not in text and "@" not in text
    t2, c2 = redact_pii("Invoice 1234 5678 9012 3456 total 42")    # 16 digits but fails Luhn -> not a card
    assert "CARD" not in c2


# ---------- dedup ----------
def test_jaccard_and_near_duplicates():
    a = "the quick brown fox jumps over the lazy dog near the river bank today"
    b = a.replace("today", "tonight")
    c = "completely different text about shipping times and tracking numbers for parcels"
    assert jaccard(a, a) == 1.0 and jaccard(a, b) > 0.7 and jaccard(a, c) == 0.0
    assert near_duplicates({"a": a, "b": b, "c": c}, threshold=0.7) == [("a", "b", round(jaccard(a, b), 3))]
    assert text_fingerprint("Hello   World") == text_fingerprint("hello world")


# ---------- index ----------
def test_ingest_incremental_lifecycle(docs: Path, tmp_path: Path):
    store = ChunkStore(tmp_path / "idx.db")
    r1 = store.ingest_dir(docs)
    assert len(r1.added) == 4 and r1.failed[0][0].endswith("fake.pdf")
    assert r1.skipped_duplicates[0][0].endswith("refund_policy_copy.md")

    r2 = store.ingest_dir(docs)
    assert r2.added == [] and len(r2.unchanged) == 4 and r2.chunks_written == 0

    (docs / "refund_policy.md").write_text("# Refund Policy\n\nRefunds are possible within 45 days.\n")
    (docs / "shipping.html").unlink()
    r3 = store.ingest_dir(docs)
    assert [Path(u).name for u in r3.updated] == ["refund_policy.md"]
    assert [Path(u).name for u in r3.deleted] == ["shipping.html"]
    assert store.search("tracking parcel") == []
    assert "45 days" in store.search("refund days")[0]["text"]


def test_search_and_export(docs: Path, tmp_path: Path):
    store = ChunkStore(":memory:")
    store.ingest_dir(docs)
    hit = store.search("accidental damage warranty")[0]
    assert hit["title"] == "Warranty Terms" and hit["page"] in (1, 3)
    assert store.search("") == [] and store.search('"; DROP TABLE chunks; --') == []
    n = store.export_jsonl(tmp_path / "chunks.jsonl")
    rows = [json.loads(line) for line in (tmp_path / "chunks.jsonl").read_text().splitlines()]
    assert n == len(rows) == store.stats()["chunks"]
    assert {"chunk_id", "section_path", "embedding_text", "metadata"} <= rows[0].keys()
    assert not any("asha.rao@example.com" in r["text"] for r in rows)


def test_cli(docs: Path, tmp_path: Path, capsys):
    from docingest.__main__ import main
    db = str(tmp_path / "c.db")
    assert main(["--db", db, "ingest", str(docs)]) == 0
    assert main(["--db", db, "search", "refund within days"]) == 0
    assert "Refund Policy" in capsys.readouterr().out
