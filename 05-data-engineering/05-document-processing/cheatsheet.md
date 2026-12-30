# 05 - Document Processing: Cheatsheet

## Pipeline
detect type -> parse -> (OCR if no text) -> normalise to Markdown -> clean -> PII redact -> dedupe/filter -> chunk + metadata -> embed/index. Keep originals; version parser/chunker; log rejects.

## Readers
```python
# PDF
from pypdf import PdfReader; [p.extract_text() for p in PdfReader(f).pages]
import fitz; doc = fitz.open(f); page.get_text("text"); page.get_text("blocks"); page.get_pixmap(dpi=300)
import pdfplumber; pdfplumber.open(f).pages[0].extract_tables()
# OCR
pytesseract.image_to_string(Image.open(png), lang="eng")
# HTML
soup = BeautifulSoup(html, "html.parser"); [t.decompose() for t in soup(["script","style","nav","footer"])]
trafilatura.extract(html, output_format="markdown")
# Office
docx.Document(f).paragraphs  (p.style.name -> "Heading 1")   pptx.Presentation(f).slides   pd.read_excel(f, sheet_name=None)
# Email
email.message_from_bytes(raw, policy=email.policy.default).get_body(("plain", "html"))
# Audio
faster_whisper.WhisperModel("small").transcribe("a.mp3")
# Do-it-all
docling.document_converter.DocumentConverter().convert(f).document.export_to_markdown()
unstructured.partition.auto.partition(filename=f)
```

## Cleaning snippets
```python
text = unicodedata.normalize("NFKC", text)
text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)                  # de-hyphenate
text = re.sub(r"(?<![.!?:])\n(?!\n)", " ", text)               # unwrap hard line breaks
text = re.sub(r"[ \t]+", " ", text); text = re.sub(r"\n{3,}", "\n\n", text)
text = re.sub(r"[\u200b-\u200f\ufeff]", "", text)              # zero-width chars
page_no = re.compile(r"^\s*(page\s*)?\d+(\s*(of|/)\s*\d+)?\s*$", re.I | re.M)
```
Repeated header/footer: lines appearing on >= 60% of pages -> remove.

## Chunking defaults
| Content | Strategy | Size |
|---|---|---|
| prose docs | heading-aware + recursive fallback | 300-800 tokens, 10-15% overlap |
| FAQs | one Q&A per chunk | natural |
| slides | one slide (+notes) per chunk | natural |
| tables | row groups + repeated header + caption | <= limit |
| code | function/class (tree-sitter) | natural |
| transcripts | time windows / speaker turns | 1-3 min |
Always: merge tiny chunks, keep section path, never split inside a table row or a code block.

## Metadata per chunk
`doc_id, chunk_id, ordinal, source_uri, title, section_path, page, char_start, char_end, doc_type, language, tenant/acl, version, content_hash, parser_version, chunker_version, created_at`

## PII regexes (validate further)
```python
EMAIL = r"[\w.+-]+@[\w-]+\.[\w.-]+"
PHONE = r"(?<!\d)(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{2,4}\)?[\s-]?)?\d{3,4}[\s-]?\d{4}(?!\d)"
CARD  = r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)"      # + Luhn check
IPV4  = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
```
Luhn: double every second digit from the right, subtract 9 if > 9, sum % 10 == 0.

## Dedup
exact: `sha256(normalised_text)`; near: word 5-gram shingles + Jaccard >= 0.8; scale: MinHash LSH (`datasketch`).

## Quality heuristics
chars per page > 200 (else OCR), alphabetic ratio > 0.6, valid UTF-8, language detected, not mostly boilerplate.

## Evaluate
CER/WER on OCR samples; table cell accuracy; chunk length histogram; random 50-chunk review; **recall@k on golden questions per config**.

## Security
validate MIME by magic bytes, size limits, sandbox parsers with timeouts, never execute macros, scan uploads, keep ACLs from source.
