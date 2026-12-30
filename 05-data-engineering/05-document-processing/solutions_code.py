"""Reference solutions for worksheet 02-data/05 Part B. They reuse the DMP5 `docingest` package
(the mini-project is the long-form answer). Run: python solutions_code.py   (needs pypdf, fpdf2, beautifulsoup4)
"""
from __future__ import annotations

import statistics
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "mini-project"))

from docingest.chunk import approx_tokens, chunk_document, recursive_split, split_sections  # noqa: E402
from docingest.clean import needs_ocr, normalise, strip_repeated_lines  # noqa: E402
from docingest.dedup import jaccard, near_duplicates  # noqa: E402
from docingest.loaders import html_to_markdown, load  # noqa: E402
from docingest.pii import luhn_valid, redact_pii  # noqa: E402
from make_samples import make_samples  # noqa: E402

# B1 normalise
assert normalise("data-\ndriven sys-\ntems are\ngreat.\n\n\nNext para.") == "datadriven systems are great.\n\nNext para."
# (note: a real hyphenated word like "data-driven" broken at the hyphen is also joined: a known trade-off)

# B2 headers/footers
pages = ["Report 2025\nAlpha text.\nPage 1 of 3", "Report 2025\nBeta text.\nPage 2 of 3", "Report 2025\nGamma text.\n3"]
assert strip_repeated_lines(pages) == ["Alpha text.", "Beta text.", "Gamma text."]

# B3 HTML -> Markdown
title, md = html_to_markdown("<html><head><title>T</title></head><body><nav>menu</nav><h1>Main</h1>"
                             "<p>Hello <b>world</b>.</p><ul><li>a</li><li>b</li></ul><footer>f</footer></body></html>")
assert title == "T" and md == "# Main\n\nHello world.\n\n- a\n\n- b"

# B4 sections
assert split_sections("# A\nx\n## B\ny\n## C\nz") == [(["A"], "x"), (["A", "B"], "y"), (["A", "C"], "z")]

# B5 recursive split
long_text = "\n\n".join(" ".join(f"word{i}_{j}" for j in range(60)) + "." for i in range(5))
parts = recursive_split(long_text, max_chars=300, overlap_chars=50)
assert all(len(p) <= 300 for p in parts) and len(parts) > 5

# B6 PII
assert luhn_valid("4539 1488 0343 6467") and not luhn_valid("4539 1488 0343 6468")
red, counts = redact_pii("Mail a@b.co or call +1 (415) 555-0100 from 192.168.0.1; card 4539148803436467.")
assert counts == {"EMAIL": 1, "CARD": 1, "IP": 1, "PHONE": 1} and "[PHONE]" in red

# B7 near duplicates
docs = {"v1": "refund within thirty days of purchase with receipt and original packaging required",
        "v2": "refund within thirty days of purchase with receipt and original packaging needed",
        "other": "shipping takes seven to fourteen days for international orders"}
assert [p[:2] for p in near_duplicates(docs, threshold=0.6)] == [("v1", "v2")] and jaccard(docs["v1"], docs["other"]) == 0

# B8 needs_ocr
assert needs_ocr("  3  ") and not needs_ocr("Readable sentence with words. " * 20)

# B9 PDF round trip (generated with fpdf2, extracted with pypdf, cleaned)
with tempfile.TemporaryDirectory() as d:
    sample = make_samples(Path(d) / "docs")
    doc = load(sample / "warranty.pdf")
    assert "Internal Use Only" not in doc.text and "Page 2 of 3" not in doc.text
    assert "one-year limited warranty covering manufacturing defects" in doc.text

    # B10 chunk statistics
    chunks = chunk_document("w", doc.pages, max_tokens=60, overlap_tokens=10)
    lengths = [approx_tokens(c.text) for c in chunks]
    tiny = sum(n < 50 for n in lengths) / len(lengths) * 100
    print(f"chunks={len(chunks)} min={min(lengths)} median={statistics.median(lengths)} max={max(lengths)} tokens; "
          f"{tiny:.0f}% below 50 tokens")
    assert max(lengths) <= 60

print("worksheet 02-data/05 reference solutions: all asserts passed")
