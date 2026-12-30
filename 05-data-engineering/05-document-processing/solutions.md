# 05 - Document Processing: Solutions

Part B reference code: [solutions_code.py](solutions_code.py), which reuses the DMP5 `docingest` package (`python solutions_code.py`; all assertions pass). The package in `mini-project/` is the full worked answer.

## Part A
1. PDFs position glyphs on pages rather than storing text flow. Problems: reading order (columns, sidebars), running headers/footers and page numbers, hyphenation and hard line breaks, ligatures/broken encodings, tables flattened into numbers, scanned pages without text, rotated pages, encryption.
2. Extract the text layer per page and apply heuristics: too few characters (e.g. < 200 non-space chars on a full page), low alphabetic ratio, many unknown/garbage glyphs, or the page is mostly an image; then OCR that page.
3. OCR accuracy depends on character size in pixels; at 72-150 DPI small fonts become a few pixels and recognition errors soar; 300 DPI is the standard trade-off between accuracy and image size.
4. It is simple, readable by LLMs, preserves structure (headings, lists, tables, code) that drives chunking and citations, and every format can be converted to it.
5. Collect lines per page; lines (normalised for page numbers) that occur on most pages (e.g. >= 60%) at the top or bottom are running headers/footers; remove them and standalone page-number lines. Position-aware tools (PyMuPDF blocks with y coordinates) make this more precise.
6. Fixed: simple, predictable sizes, but cuts sentences and mixes topics. Recursive: respects paragraphs/sentences, still ignores document structure. Structure-aware: coherent sections with heading paths and good citations, but depends on parse quality and produces uneven sizes (needs recursive fallback and merging).
7. Many chunks are ambiguous on their own ("it", "this policy", "the limit"); title + heading path tells the embedding model what the chunk is about, improving retrieval and letting users see where the answer came from.
8. Index small, precise chunks for matching, but return their larger parent (section/page) to the LLM so it has enough context.
9. Never split a row; group rows into chunks that fit the limit; repeat the header row (and caption/table title) in every chunk; serialise as Markdown (small/simple) or HTML (merged cells) or row sentences ("Region: North, Q1: 1.2M") for retrieval; keep numbers exact.
10. Model limits and costs are in tokens; characters per token vary by language, numbers and code (e.g. Hindi or code use more tokens per character), so character counts can overflow limits.
11. Citations: `source_uri`, `title`, `page`/slide/timestamp, `section_path`, `chunk_id`, char offsets, version/updated date. Access control: `tenant`, `acl`/allowed groups/users, source permissions, classification/sensitivity.
12. Once embedded/indexed, PII spreads to vector DBs, caches, logs and LLM prompts (possibly third-party). Redacting before indexing minimises exposure; output filtering is an extra layer, not a replacement.
13. Exact: hash of normalised text. Near: shingles + Jaccard, MinHash + LSH, SimHash, or embedding cosine similarity.
14. RAG: duplicates fill top-k with the same content, reducing diversity and wasting context; conflicting versions cause contradictory answers. Training: memorisation, overweighting, and train/test leakage inflating evaluation scores.
15. Detect it (listing diff, delete events, tombstones), delete its chunks/vectors/cache entries, record the deletion, and verify with periodic reconciliation.
16. Per-document update: content changed for some documents. Full re-index (new version, blue/green): parser/cleaning/chunking logic changes, embedding model change, index configuration changes (e.g. HNSW parameters, metadata schema).
17. Build a labelled sample (diverse document types), measure extraction quality (CER/WER, table cell accuracy, reading-order errors), then the end-to-end retrieval metric (recall@k on golden questions) with everything else fixed; also throughput and cost.
18. Validate type by magic bytes and size limits, reject mismatches, scan for malware, parse in a sandbox/separate worker with timeouts and memory limits, never execute macros/scripts, protect against zip bombs and XML external entities, store originals privately with access control.
19. Parse headers (thread id, from/to, date, subject), remove quoted replies and signatures, deduplicate messages across the thread, process attachments as separate linked documents, keep sender/recipients for ACLs, chunk per message or per thread summary.
20. For complex layouts, charts, handwriting, forms or tables where classic tools fail; risk: hallucinated or altered text/numbers, cost and latency, privacy of sending documents to an API. Mitigate with validation, confidence checks and human review.

## Part B notes
- B1: the solution shows the classic trade-off: joining `-\n` also merges genuinely hyphenated compounds broken at the hyphen ("data-\ndriven" -> "datadriven"); a dictionary check can decide which to keep.
- B2: only lines containing "page" are digit-normalised; body lines must repeat exactly, otherwise "Body text 1", "Body text 2" would be mistaken for a footer (a bug caught by the DMP5 tests).
- B9/B10: the generated PDF has short sections, so all chunks are small (< 50 tokens): in a real corpus that would suggest merging sections or using a parent-child scheme.

## Part C
1. Running header/footer not removed. Detect repeated lines across pages (or by position) and remove; add a regression test for that source.
2. Chunks lack context. Add title + section path to the embedded text (contextual headers), use structure-aware chunking, parent-child retrieval, or LLM-generated chunk context.
3. Hyphenation at line breaks: de-hyphenate (`(\w)-\n(\w)` -> joined) during normalisation; also consider stemming/fuzzy keyword search.
4. Naive text extraction ignores layout. Use a layout-aware extractor (PyMuPDF blocks sorted by column, Docling, unstructured hi_res) that determines reading order.
5. Table split without headers. Chunk tables by row groups and repeat the header row and caption in each chunk (or serialise rows as "column: value" sentences).
6. Old chunks not removed on update. Replace a document's chunks atomically (delete old + insert new in one transaction, keyed by document id), version documents, and invalidate caches.
7. The phone regex is too broad. Require digit-count ranges, separators typical for phones, and exclude tokens attached to letters/hyphens (`(?<![\w-])`), as in `docingest/pii.py`; test with known false positives.

## Part D (outline)
| Source | Tools | Intermediate | Chunking | Metadata | PII | Quality checks |
|---|---|---|---|---|---|---|
| Scanned claim forms (handwriting) | cloud form OCR (Textract/Azure DI) or VLM with JSON schema + human review | JSON fields + Markdown transcript | one chunk per form section; structured fields stored in DB | claim id, policy id, page, field confidence | heavy: names, IDs, health data; redact or restrict access | field-level confidence thresholds, sampled human QA, CER on sample |
| Policy PDFs with tables | Docling / PyMuPDF + table extraction | Markdown with tables | heading-aware, tables by row groups with headers | product, version, effective date, section path, page | low (templates) | table cell accuracy sample, retrieval eval |
| Emails with attachments | `email` parser, attachment recursion | Markdown per message + linked attachment docs | per message / thread | thread id, from/to, date, ACL = mailbox participants | redact contact details, account numbers | dedupe quoted text, language detection |
| Call recordings | faster-whisper + diarisation | timestamped transcript | 1-2 min windows or topic segments | call id, agent, timestamps, product | redact card numbers spoken aloud, names | WER sample, missing-audio detection |

## Part E
1. NFKC.
2. About 300-800 tokens with 10-15% overlap (then tune by measuring).
3. Luhn.
4. `datasketch`.
5. Docling, unstructured (hi_res), Marker, LayoutParser, Azure Document Intelligence, Textract, PyMuPDF (blocks).
