# 05 - Document Processing: Worksheet

Setup: `pip install pypdf fpdf2 beautifulsoup4`. Reference code: `solutions_code.py`.

## Part A: Concepts
1. Why is a PDF hard to turn into text? Name five problems.
2. How do you decide whether a PDF page needs OCR?
3. Why render pages at 300 DPI for OCR?
4. Why is Markdown a good intermediate representation?
5. How do you detect and remove repeated headers and footers?
6. Fixed-size vs recursive vs structure-aware chunking: pros and cons.
7. Why include the section path/title in a chunk's embedded text?
8. What is parent-child (small-to-big) retrieval?
9. How should tables be chunked and serialised for LLMs?
10. Why count tokens rather than characters for chunk sizes?
11. Which metadata fields are needed for citations? For access control?
12. Why redact PII before indexing rather than only at answer time?
13. Exact vs near-duplicate detection: methods for each.
14. Why are duplicates harmful in a RAG index? In training data?
15. How do you handle a document that was deleted at the source?
16. What changes trigger a full re-index versus a per-document update?
17. How do you evaluate a new PDF parser objectively?
18. What security precautions apply to user-uploaded files?
19. How should email threads be processed?
20. When would you use a VLM for parsing, and what is the risk?

## Part B: Coding
1. `normalise(text)`: NFKC, remove zero-width characters, de-hyphenate line breaks, unwrap hard-wrapped lines, collapse whitespace, keep paragraph breaks.
2. `strip_repeated_lines(pages, min_ratio=0.6)`: remove lines that appear on at least 60% of pages (headers/footers) and standalone page numbers.
3. `html_to_markdown(html)`: drop script/style/nav/footer; convert h1-h3 to `#`, `##`, `###`; list items to `- `; paragraphs separated by blank lines; return title too.
4. `split_sections(markdown)`: return `(section_path, text)` pairs using heading levels (e.g. `["Policy", "Refunds"]`).
5. `recursive_split(text, max_chars, overlap)`: split by paragraphs, then sentences, then words; add overlap between consecutive chunks.
6. `luhn_valid(number)` and `redact_pii(text)` for emails, phone numbers, IPv4 and Luhn-valid card numbers, returning the redacted text and counts per type.
7. `jaccard(a, b, n=5)` on word shingles and `near_duplicates(docs, threshold)` returning pairs.
8. `needs_ocr(page_text)` heuristic (length and alphabetic ratio).
9. Generate a 2-page PDF with `fpdf2` (headings + paragraphs + a footer with page numbers), extract with `pypdf`, then clean it with your functions and compare with the source text.
10. Count chunk length statistics (min/median/max) and the percentage of chunks below 50 tokens (`len(text)/4`).

## Part C: Debug these
1. Chunks contain "Company Confidential - Page 3 of 12" in every chunk.
2. Retrieval returns chunks that say "this applies to all of them" without context.
3. Search for "information" misses a PDF where the word is split as "infor-" + "mation".
4. A two-column paper's chunks mix sentences from both columns.
5. A large table's chunks contain numbers without column names.
6. After updating a policy PDF, answers cite both the old and the new version.
7. Phone-number redaction removes order numbers like `ORD-2025-1234567`.

## Part D: Design
Design the processing for an insurance company's documents: scanned claim forms (handwriting), digital policy PDFs with tables, emails with attachments, and call-centre recordings. For each: tools, intermediate format, chunking, metadata, PII handling, quality checks.

## Part E: Quick quiz
1. Which Unicode normalisation form folds ligatures like "ﬁ"?
2. A good default chunk size range for prose?
3. Which checksum validates card numbers?
4. Library for MinHash LSH?
5. Two tools that do layout-aware PDF parsing?
