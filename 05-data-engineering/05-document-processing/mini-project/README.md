# DMP5 - docingest: Document Ingestion for RAG

**Module:** 02-data / 05 Document processing | **Needs:** Python 3.10+, `pypdf fpdf2 beautifulsoup4 pytest` (`pip install -r requirements.txt`)

## Goal
Build the ingestion half of a RAG system: take a folder of mixed documents (PDF, HTML, Markdown, text), detect types safely, extract and clean text, convert to Markdown, redact PII, skip duplicates, chunk with heading context and page numbers, and store chunks incrementally (added/updated/unchanged/deleted) with BM25 search and a JSONL export ready for embedding (track 04).

## Files
| File | Purpose |
|---|---|
| `docingest/loaders.py` | `detect_type` (magic bytes), `html_to_markdown`, PDF loading with header/footer removal and heading promotion, `load` |
| `docingest/clean.py` | `normalise`, `strip_repeated_lines`, `needs_ocr` |
| `docingest/chunk.py` | `split_sections`, `recursive_split`, `chunk_document`, `Chunk.embedding_text` |
| `docingest/pii.py` | regex + Luhn-validated redaction of emails, cards, IPs, phones |
| `docingest/dedup.py` | fingerprints, shingles, Jaccard, near-duplicate pairs |
| `docingest/index.py` | `ChunkStore`: incremental ingest, atomic replace, deletes, FTS5 search, JSONL export, stats |
| `docingest/__main__.py` | CLI (`python -m docingest ...`) |
| `make_samples.py` | creates sample docs: Markdown policy, HTML page with table and boilerplate, notes with PII, a duplicate, a fake PDF, a 3-page PDF with running header/footer |
| `tests/test_docingest.py` | 16 tests |

## Run
```bash
cd mini-project
pip install -r requirements.txt
python make_samples.py sample_docs
python -m docingest --db docs.db ingest sample_docs
python -m docingest --db docs.db ingest sample_docs          # second run: all unchanged
python -m docingest --db docs.db search "accidental damage warranty"
python -m docingest --db docs.db export chunks.jsonl
python -m docingest --db docs.db stats
pytest
```
First ingest output:
```
added=4 updated=0 unchanged=0 deleted=0 duplicates=1 failed=1 chunks_written=12
  FAILED sample_docs/fake.pdf: UnsupportedDocument: ... unsupported type 'mismatch'
  duplicate sample_docs/refund_policy_copy.md == sample_docs/refund_policy.md
```
Exported chunks (page | section path | text):
```
1 | Warranty Terms > Coverage           | All electronics include a one-year limited warranty ...
2 | Warranty Terms > Claims             | To make a warranty claim, contact support ...
- | Shipping Information > Delivery times | | Region | Standard | Express | ...
- |                                     | Customer Asha Rao ([EMAIL], [PHONE]) reported ... card [CARD] ...
```

## How it works

```mermaid
flowchart TD
    F[file in folder] --> H{file hash + parser version<br/>same as stored?}
    H -->|yes| UN[unchanged: skip]
    H -->|no| DT[detect_type by magic bytes]
    DT -->|mismatch / unsupported| FAIL[failed list, continue with next file]
    DT -->|pdf| PDF[pypdf per page -> strip repeated lines<br/>-> needs_ocr warnings -> promote headings]
    DT -->|html| HTML[drop script/nav/footer -> Markdown<br/>headings, lists, table rows]
    DT -->|md / txt| TXT[read UTF-8]
    PDF --> N[normalise: NFKC, de-hyphenate, unwrap lines]
    HTML --> N
    TXT --> N
    N --> PII[redact_pii per page]
    PII --> DUP{text fingerprint equals<br/>another document?}
    DUP -->|yes| SKIP[duplicate: skip]
    DUP -->|no| CH[chunk_document: sections with heading path<br/>-> recursive split -> merge tiny]
    CH --> TX[transaction: delete old doc rows -> insert doc + chunks<br/>FTS index updated by triggers]
    TX --> DEL[after the folder: documents missing from source -> delete]
```

### Safe type detection
`detect_type` reads the first 512 bytes: `%PDF-` means PDF, `PK\x03\x04` means a zip-based Office file, `<html` means HTML. A file named `.pdf` whose bytes are not a PDF is a **mismatch** and is rejected: never trust extensions (security and robustness). Files over 50 MB are refused. One failing file is recorded in `failed` and does not stop the run.

### PDF extraction and cleaning
1. `pypdf` extracts text per page (page numbers are kept for citations).
2. `strip_repeated_lines` removes lines that appear on at least 60% of pages (running header "Example Shop - Internal Use Only") and page-number lines ("Page 2 of 3"). Only lines containing "page" are digit-normalised, so body text like "Step 1"/"Step 2" is not mistaken for a footer.
3. `needs_ocr` flags pages with little or non-alphabetic text (recorded in `warnings`; plug in Tesseract/PaddleOCR there).
4. `promote_headings` turns short title-like lines (no final punctuation) into Markdown headings, because PDFs carry no markup. This heuristic works for simple documents; layout-aware parsers (Docling, PyMuPDF fonts/sizes) do it properly.
5. `normalise` applies NFKC (ligatures, full-width chars), removes zero-width characters, joins `infor-\nmation`, unwraps hard-wrapped lines while keeping blank lines, headings, list items and table rows.

### HTML to Markdown
Removes `script`, `style`, `nav`, `header`, `footer`, `aside`, `form`; prefers `<main>`/`<article>`; converts `h1-h4` to `#`, list items to `- `, table rows to `| a | b |` lines kept together.

### PII redaction
Order matters: emails, then card numbers (validated with the **Luhn** checksum so random 16-digit numbers are not redacted), IPv4, then phones (digit count 10-13, not attached to letters or hyphens, so `ORD-2025-1234567` survives). Counts per type are stored in `documents.pii_counts`. Names and addresses need NER (Presidio/spaCy): see extensions.

### Chunking
- `split_sections` walks Markdown headings and keeps a **heading stack**: `Warranty Terms > Claims`. The stack is carried **across pages**, so a section starting on page 1 keeps its path on page 2.
- `recursive_split` packs paragraphs up to `max_tokens * 4` characters; oversized paragraphs are split into sentences, then words; consecutive chunks overlap by about `overlap_tokens`, starting at a word boundary. Tables and code blocks are kept whole when possible.
- Chunks smaller than `min_tokens` are merged with the previous chunk of the same section.
- `Chunk.embedding_text(title)` prepends `title | section path` to the chunk: the text that should be embedded (contextual header). Metadata includes approximate tokens, chunker version and a text hash.

### Incremental store
- Unchanged = same file hash **and** same parser version (changing `PARSER_VERSION` forces re-processing).
- Updates replace a document and all its chunks in **one transaction** (`ON DELETE CASCADE` + FTS triggers).
- Duplicates by normalised-text fingerprint are skipped and reported.
- Files missing from the source folder are **deleted** from the index (the step most pipelines forget).
- `search` uses FTS5 BM25 over `embedding_text` with user input reduced to quoted tokens (no query-syntax injection).
- `export_jsonl` writes one JSON object per chunk: the input of an embedding/vector-indexing job.

## Tasks
Core:
1. Run the flow above; open `chunks.jsonl` and review every chunk: would each be understandable on its own?
2. Change `--max-tokens` to 60 and 800; compare chunk counts and search results.
3. Edit `refund_policy.md`, delete `shipping.html`, re-ingest, and confirm `updated`/`deleted` in the report and in search.
4. Add a `--min-tokens` CLI option and a test for tiny-chunk merging.

Extensions (pick 2):
- **OCR fallback**: for pages flagged by `needs_ocr`, render with PyMuPDF at 300 DPI and run `pytesseract`; test with an image-only PDF.
- **DOCX/PPTX loaders**: `python-docx` (styles -> headings) and `python-pptx` (one chunk per slide + notes).
- **Docling comparison**: parse the same PDFs with Docling, compare chunks and search results.
- **Presidio**: add NER-based detection of names/locations; measure false positives on 20 sample sentences.
- **MinHash LSH**: replace pairwise near-duplicate search with `datasketch` for 10k documents.
- **Token-accurate sizes**: use `tiktoken` instead of `len/4`.
- **Embeddings**: embed `embedding_text` with `sentence-transformers` and store vectors in DMP1's Postgres/pgvector schema; compare BM25 vs vector vs hybrid on 15 questions.
- **Orchestrate**: run ingestion as a DMP4 `minidag` pipeline (discover -> parse -> chunk -> index -> stats).
- **Access control**: read an `acl` sidecar (`file.acl.json`) and filter search by user groups.

## Acceptance checklist
- [ ] 16 tests pass and your additions are tested
- [ ] You can explain why type detection uses bytes, and what happens to `fake.pdf`
- [ ] You can explain each cleaning step and its risk of over-cleaning
- [ ] You can explain how heading paths survive page breaks and why chunks get contextual headers
- [ ] You can explain the incremental lifecycle: unchanged, updated, duplicate, failed, deleted

## Troubleshooting
| Problem | Fix |
|---|---|
| PDF text is empty | scanned PDF: needs OCR (see `warnings`) |
| Wrong headings in PDFs | `promote_headings` is a heuristic; use font-size info (PyMuPDF `get_text("dict")`) or Docling |
| Everything re-processed each run | file content changes (timestamps inside generated files) or `PARSER_VERSION` changed |
| Legit numbers redacted | tighten `PHONE`/`CARD` patterns; add tests for the false positive |
| `ModuleNotFoundError: docingest` | run from `mini-project/` (or set `PYTHONPATH`) |
