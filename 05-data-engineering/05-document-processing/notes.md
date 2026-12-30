# 05 - Document Processing: Notes

Goal: turn messy real-world documents (PDFs, scans, Office files, HTML, emails, audio) into clean, structured, well-chunked text with rich metadata, the foundation of every RAG system. Retrieval quality is capped by parsing and chunking quality.

## Contents
1. The ingestion pipeline at a glance
2. File types and how to read them
3. PDFs in depth
4. OCR and scanned documents
5. Layout, tables, figures
6. HTML and web content
7. Office, email, audio/video
8. Normalisation and cleaning
9. Chunking strategies
10. Metadata and citations
11. PII detection and redaction
12. Deduplication and quality filtering
13. Multilingual text and encodings
14. Incremental ingestion, versioning and deletes
15. Evaluating parsing and chunking
16. Tools landscape

---

## 1. The ingestion pipeline at a glance

```mermaid
flowchart LR
    SRC[Sources: uploads, S3, SharePoint,<br/>Confluence, web, email] --> DET[Detect type<br/>MIME + magic bytes]
    DET --> PARSE[Parse / extract<br/>text, layout, tables, images]
    PARSE --> OCR{Has text layer?}
    OCR -->|no| O[OCR]
    OCR -->|yes| NORM
    O --> NORM[Normalise to Markdown<br/>headings, lists, tables]
    NORM --> CLEAN[Clean: boilerplate, headers/footers,<br/>hyphenation, whitespace, encoding]
    CLEAN --> PII[PII detect / redact]
    PII --> DEDUP[Dedupe + quality filter]
    DEDUP --> CHUNK[Chunk + enrich metadata]
    CHUNK --> OUT[(Chunks: text + metadata<br/>-> embedding + index)]
```
Principles: keep the **original file**; make every step **deterministic and versioned** (parser version in metadata); preserve **structure** (headings, tables, pages) because it drives chunking and citations; log rejects; measure quality on a sample.

## 2. File types and how to read them

| Type | Python tools | Notes |
|---|---|---|
| TXT / Markdown | built-in, `markdown-it-py` | detect encoding (`charset-normalizer`) |
| PDF (digital) | `pypdf`, **PyMuPDF (`fitz`)**, `pdfplumber`, `pdfminer.six` | text layer exists; layout varies |
| PDF (scanned) | OCR: Tesseract (`pytesseract`), PaddleOCR, EasyOCR, Surya, docTR; cloud OCR | needs image pre-processing |
| Mixed, complex layout | **Docling**, `unstructured`, Marker, LlamaParse, Azure Document Intelligence, AWS Textract, Google Document AI | layout analysis + tables + reading order |
| DOCX / PPTX / XLSX | `python-docx`, `python-pptx`, `openpyxl`, `pandas.read_excel`; LibreOffice headless to convert | styles give headings |
| HTML | `beautifulsoup4`, `lxml`, `trafilatura` (main-content extraction), `readability-lxml` | remove nav/ads/scripts |
| JS-rendered pages | Playwright/Selenium, Firecrawl, Crawl4AI | respect robots.txt and terms |
| Email (EML/MSG) | `email` stdlib, `extract-msg`, `mail-parser` | threads, quoted replies, attachments |
| Images | Pillow, OpenCV + OCR, VLMs for captions/charts | |
| Audio / video | Whisper / faster-whisper, `ffmpeg`, pyannote (speakers) | timestamps for citations |
| Code | `tree-sitter` | chunk by function/class |
| JSON / CSV / DB rows | pandas, SQL | render rows to text with field names, or keep structured (text-to-SQL) |

**Type detection**: trust content, not extensions: `python-magic`/`filetype` (magic bytes: `%PDF-`, `PK\x03\x04` for zip-based Office files). Validate size and type at upload time (security: zip bombs, malicious PDFs; parse untrusted files in sandboxes with timeouts and memory limits).

## 3. PDFs in depth

A PDF is a **page-description format**, not a text document: it positions glyphs on pages. "Text" must be reconstructed.
Problems you will meet:
- **Reading order**: multi-column layouts, sidebars, footnotes; naive extraction interleaves columns.
- **Headers/footers/page numbers** repeated on every page (noise in chunks).
- **Hyphenation** at line ends (`infor-\nmation`), hard line breaks inside sentences.
- **Ligatures and odd encodings** (`ﬁ` -> `fi`), missing or wrong ToUnicode maps (garbage characters), invisible text layers.
- **Tables** become streams of numbers without structure.
- **Scanned pages** have no text (or a bad OCR layer).
- **Encrypted/password-protected** files, forms, annotations, attachments.
Strategy: try a fast text extractor (PyMuPDF/pypdf) -> check quality per page (characters per page, ratio of valid words) -> fall back to OCR or a layout model for bad pages. Keep **page numbers** for citations.

```python
from pypdf import PdfReader
reader = PdfReader("doc.pdf")
pages = [(i + 1, page.extract_text() or "") for i, page in enumerate(reader.pages)]
meta = reader.metadata    # title, author, creation date

import fitz  # PyMuPDF: fast, good layout info
doc = fitz.open("doc.pdf")
for page in doc:
    blocks = page.get_text("blocks")          # (x0, y0, x1, y1, text, block_no, type) for layout-aware ordering
    md = page.get_text("text")
```

## 4. OCR and scanned documents

```mermaid
flowchart LR
    IMG[Page image 300 DPI] --> PRE[Pre-process: grayscale, deskew,<br/>denoise, binarise, contrast]
    PRE --> DETECT[Text detection: lines/words]
    DETECT --> REC[Recognition: characters + confidence]
    REC --> LAYOUT[Reading order + layout]
    LAYOUT --> POST[Post-process: spell/lexicon, confidence filter]
```
- Render PDF pages at **300 DPI** (`page.get_pixmap(dpi=300)`); low resolution destroys accuracy.
- Engines: **Tesseract** (`pytesseract.image_to_string(img, lang="eng+hin")`, `--psm` modes for layout), **PaddleOCR** (strong multilingual, tables), EasyOCR, docTR, Surya (layout + OCR), TrOCR (handwriting). Cloud: Textract, Azure Document Intelligence, Google Document AI (forms, tables, key-value pairs).
- **VLMs** (GPT-4o-class, Gemini, Qwen-VL) can transcribe pages to Markdown including tables, but can hallucinate: validate numbers, keep confidence/human review for critical data.
- Measure **CER/WER** (character/word error rate) against hand-typed ground truth on a sample.
- Keep word-level bounding boxes when you need visual citations (highlight on the page).

## 5. Layout, tables, figures

- **Layout analysis** classifies regions: title, heading, paragraph, list, table, figure, caption, header/footer, footnote; and determines reading order. Tools: Docling (DocLayNet models), LayoutParser, Surya, `unstructured` (`partition_pdf(strategy="hi_res")`), Azure layout model.
- **Tables**: extract to a structure (rows/cells), then serialise for LLMs: **Markdown tables** for small tables, HTML for merged cells, or one sentence per row ("Region: North, Q1 revenue: 1.2M") for retrieval. Keep the table caption and headers with every chunk of a large table. Tools: pdfplumber (`page.extract_tables()`), Camelot (lattice/stream), Docling TableFormer, Table Transformer.
- **Figures/charts**: store the image, caption with a VLM ("describe this chart and its key numbers"), index the caption; keep a link to the image for multimodal answers (track 05 vision).
- **Forms**: key-value extraction (Document AI, Donut, VLM with a JSON schema).

## 6. HTML and web content

```python
from bs4 import BeautifulSoup
soup = BeautifulSoup(html, "html.parser")
for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "noscript"]):
    tag.decompose()
main = soup.find("main") or soup.find("article") or soup.body
title = soup.title.string if soup.title else ""
for h in main.find_all(["h1", "h2", "h3"]): ...    # convert headings to Markdown "#", "##"
```
- Prefer main-content extractors (`trafilatura.extract(html, output_format="markdown")`).
- Preserve links (as references), lists, code blocks, tables; resolve relative URLs; record canonical URL and last-modified.
- Crawling: robots.txt, rate limits, sitemaps, dedupe by canonical URL, avoid crawler traps (calendars, infinite params).

## 7. Office, email, audio/video

- DOCX: paragraphs with styles (`Heading 1` -> `#`), tables, comments, tracked changes (accept or ignore consciously), headers/footers.
- PPTX: one chunk per slide (title + body + **speaker notes**), slide number for citation.
- XLSX: sheets as tables; often better served by structured querying than embeddings; describe sheet/columns in metadata.
- Email: parse headers (from, to, date, subject, thread id), strip quoted replies and signatures, process attachments recursively, respect access control (mailbox owner).
- Audio/video: ASR with Whisper (`faster-whisper` for speed), diarisation for speakers, chunk by time windows/topics, keep timestamps (`[00:12:30]`) for citations.

## 8. Normalisation and cleaning

Target a **single intermediate representation**, usually Markdown (headings, lists, tables) plus metadata, regardless of the source format. Then clean:
| Problem | Fix |
|---|---|
| Unicode variants, ligatures, full-width chars | `unicodedata.normalize("NFKC", text)` |
| Hyphenated line breaks | `re.sub(r"(\w)-\n(\w)", r"\1\2", text)` (careful with real hyphens) |
| Hard line wraps inside paragraphs | join lines not ending in sentence punctuation; keep blank lines as paragraph breaks |
| Repeated headers/footers | detect lines repeated on most pages (same text at the same position) and remove |
| Page numbers | regex like `^\s*(Page )?\d+( of \d+)?\s*$` |
| Excess whitespace, control chars | collapse spaces, strip zero-width and control characters |
| Boilerplate (legal footers, nav) | rules per source, main-content extraction |
| Encoding errors (mojibake) | detect encoding; `ftfy.fix_text` |
| Empty/garbage pages | quality heuristics: chars per page, alphabetic ratio, dictionary-word ratio |
Keep cleaning rules **source-specific and tested**; never over-clean (removing numbers or units can destroy meaning).

## 9. Chunking strategies

Why chunk: embedding models and LLM contexts have limits; smaller focused chunks retrieve more precisely; too small loses context.

| Strategy | How | Pros | Cons |
|---|---|---|---|
| Fixed size (chars/tokens) + overlap | slide a window (e.g. 500 tokens, 50 overlap) | simple, predictable | cuts sentences, mixes topics |
| Recursive character splitting | split by `\n\n`, then `\n`, then sentence, then word until under the limit | respects natural boundaries | still structure-blind |
| Sentence-based | group sentences up to a size | clean boundaries | needs a sentence splitter |
| **Structure-aware** | split by headings/sections/pages/slides/table rows; carry the heading path | coherent chunks, great citations | needs good parsing |
| Semantic | split where embedding similarity between consecutive sentences drops | topic-coherent | costlier, tuning |
| Parent-child (small-to-big) | index small chunks, return their larger parent section | precise retrieval + enough context | more storage/logic |
| Contextual chunk headers | prepend document title + section path (+ LLM-written context) to each chunk before embedding | disambiguates chunks ("it", "this policy") | longer chunks, extra cost if LLM-generated |
| Late chunking | embed the whole document with a long-context model, then pool per chunk | context-aware embeddings | model support needed |
| Specialised | code by function (AST), tables by row groups with headers, chat by conversation turns, transcripts by time | fits the data | per type logic |

Guidelines:
- Start with **structure-aware + recursive fallback**, 300-800 tokens, 10-15% overlap; then **measure** retrieval quality (recall@k) and tune.
- Always include **heading path** and document title in metadata (and often in the embedded text).
- Never split tables mid-row; repeat table headers in each table chunk.
- Avoid tiny chunks (< 50 tokens): merge with neighbours.
- Count **tokens**, not characters, when targeting a model limit (`tiktoken` or the model's tokenizer); about 4 characters per token in English.

```mermaid
flowchart TD
    D[Document as Markdown] --> S[Split by headings -> sections with path<br/>e.g. Policy > Refunds > Exceptions]
    S --> Q{section <= max tokens?}
    Q -->|yes| C[chunk = section]
    Q -->|no| R[recursive split: paragraphs -> sentences -> words<br/>with overlap]
    R --> C
    C --> M{chunk < min tokens?}
    M -->|yes| MERGE[merge with next chunk in same section]
    M -->|no| OUT[chunk + metadata]
    MERGE --> OUT
```

## 10. Metadata and citations

Store per chunk (and use for filtering, ranking, ACLs, citations):
| Field | Example | Use |
|---|---|---|
| `doc_id`, `chunk_id`, `ordinal` | `doc_42`, `doc_42#7` | identity, ordering, neighbours |
| `source_uri`, `title` | `s3://kb/policies/refunds.pdf` | citations, links |
| `section_path` | `Refund policy > Exceptions` | context, display |
| `page` / `slide` / `timestamp` | `p. 4` | precise citations |
| `char_start`, `char_end` | offsets in normalised text | highlight source |
| `doc_type`, `language` | `policy`, `en` | filtering |
| `created_at`, `updated_at`, `version`, `content_hash` | | freshness, incremental updates |
| `acl` / `tenant` / `allowed_groups` | `["hr", "managers"]` | **permission filtering at query time** |
| `parser`, `parser_version`, `chunker_version` | `pypdf 5.x`, `v2` | reproducibility, re-processing |
| `pii_redacted` | `true` | compliance |

Enrichment (optional, often LLM-based): summaries, keywords, questions this chunk answers (hypothetical questions), entities, classification labels.

## 11. PII detection and redaction

- PII: names, emails, phone numbers, addresses, IDs (Aadhaar, PAN, SSN, passport), card numbers, bank accounts, IPs, health data, etc. Regulations: GDPR, DPDP Act (India), HIPAA, CCPA.
- Methods: **regex + validation** (emails, phones, card numbers with Luhn checksum, IBAN), **NER models** (spaCy, Presidio analyzers, transformer NER), LLM-based detection for context-dependent cases.
- Actions: **redact** (`[EMAIL]`), **mask** (`****1234`), **pseudonymise** (consistent fake values or hashes, reversible with a vault if needed), drop documents, restrict access.
- Where: before indexing (so PII never reaches embeddings/vector DB) and on outputs (guardrails).
- Microsoft **Presidio** combines regex, checksums and NER with anonymisers.
- False positives (order numbers looking like phones) and false negatives (names) are unavoidable: measure on a labelled sample, combine with access control; do not rely on redaction alone.

## 12. Deduplication and quality filtering

- **Exact duplicates**: hash of normalised text (`sha256`).
- **Near duplicates** (versions, templated pages, copied paragraphs): shingling (word n-grams) + **Jaccard similarity**; at scale **MinHash + LSH** (`datasketch`), SimHash; or embedding cosine similarity.
- Why: duplicates waste index space and crowd out diverse results in top-k; for training data they cause memorisation and eval leakage.
- **Quality filters**: minimum length, alphabetic ratio, language, boilerplate ratio, perplexity filters (for training corpora), toxicity, encoding garbage.

## 13. Multilingual text and encodings

- Always decode explicitly (UTF-8); detect unknown encodings (`charset-normalizer`).
- Normalise Unicode (NFKC), handle right-to-left scripts, Indic scripts (combining marks: never split inside grapheme clusters), CJK (no spaces: character-based or model tokenisers for chunk sizing).
- Detect language per document/chunk (`langdetect`, `fasttext lid.176`, `lingua`), store it in metadata, choose multilingual embedding models (e5-multilingual, bge-m3) or translate.
- OCR language packs must match the document (`lang="eng+hin"`).

## 14. Incremental ingestion, versioning and deletes

- Identify documents by a stable `source_uri`/id; detect changes by `etag`/`last_modified`/`content_hash`.
- Changed document -> re-parse, re-chunk, re-embed only that document; replace its chunks atomically (DMP1 pattern).
- Removed document -> delete its chunks and vectors (tombstones), also from caches.
- Parser/chunker/embedding-model changes -> new **index version** built in the background, evaluated, then switched (blue/green).
- Store artefacts per stage (raw, parsed, chunks) so you can re-run from the stage that changed.

## 15. Evaluating parsing and chunking

| What | How |
|---|---|
| Text extraction quality | compare to ground truth on a sample: CER/WER, missing sections, reading-order errors |
| Table extraction | cell-level accuracy on sample tables; check numbers |
| Chunk quality | distribution of lengths, % tiny/huge chunks, % chunks with headings, manual review of 50 random chunks |
| Retrieval impact | the real test: recall@k / MRR on a golden question set for each parser/chunker configuration (track 04) |
| Throughput and cost | pages/second, cost per 1,000 pages (OCR/VLM/cloud APIs) |
Keep an **ablation table**: parser x chunk size x overlap x header injection -> recall@5.

## 16. Tools landscape

| Need | Open source | Managed |
|---|---|---|
| All-in-one parsing | Docling, unstructured, Marker, MinerU | LlamaParse, Unstructured API, Reducto |
| PDF text | PyMuPDF, pypdf, pdfplumber | |
| OCR | Tesseract, PaddleOCR, docTR, Surya, EasyOCR | Textract, Azure Document Intelligence, Google Document AI |
| HTML | trafilatura, BeautifulSoup, readability | Firecrawl |
| Chunking | LangChain text splitters, LlamaIndex node parsers, semantic-chunkers, chonkie | |
| PII | Presidio, spaCy, scrubadub | AWS Comprehend PII, Google DLP |
| Dedup | datasketch (MinHash LSH), text-dedup | |
| Pipelines | unstructured ingest, LlamaIndex IngestionPipeline, Haystack pipelines, custom + orchestrator | |
Choose by measuring on **your** documents; vendor demos use clean samples.
