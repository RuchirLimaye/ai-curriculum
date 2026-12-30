# 02 - OCR, VLMs & Multimodal: Worksheet

Setup: Python 3.12+ (CPU-only, no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Why should scanned PDFs be rendered at **300 DPI** rather than 72 DPI before running OCR?
2. Compare **classic OCR + layout**, **Docling/Donut**, and **VLM + schema** on cost, latency, and chart/diagram understanding.
3. Why is **field-level F1** better than raw `CER` for evaluating an invoice extractor?
4. How does **ColPali** retrieve chart-heavy PDF pages without running OCR first, and what is the storage trade-off?
5. Why can text-only PII redaction miss sensitive data in scanned PDFs or screenshots?

## Part B: Coding & Math
1. **CER math:** Reference text is `"INV-1042"` (8 chars). OCR outputs `"INV-1O42"` (`0` -> `O`, 1 substitution). Compute `CER`.
2. Implement `levenshtein(a, b)` and `character_error_rate(pred, ref)`.
3. Implement `field_f1(pred_fields, gold_fields)` for structured key-information extraction.
4. Implement `route_page(has_text_layer, has_charts_or_handwriting)` returning `"text"`, `"ocr_layout"`, or `"vlm"`.
5. Implement `maxsim_score(query_tokens, page_patches)` for ColPali-style late-interaction retrieval.

## Part C: Debug these
1. A VLM invoice extractor returns valid JSON `{"subtotal": 100.0, "tax": 10.0, "total": 180.0}` from a blurry scan and saves it straight to accounting. What validation step is missing?
2. Sending 4,000×6,000px scans to a VLM costs 4× more tokens per page than expected. Why, and what fix cuts cost without hurting readability?
3. A PDF has a hidden/garbled text layer (`"x#9@!"`) from an old scanner. Your router sees `len(text) > 0` and skips OCR! How should you fix the router?

## Part D: Design
Design the ingestion & retrieval pipeline for [P05 - Multimodal Document RAG](../../12-projects/P05-multimodal-doc-rag/README.md) handling financial PDFs with prose, multi-page tables, and bar charts:
- Page-level routing (text vs OCR/layout vs VLM/ColPali)
- Structured table/chart indexing + page citations
- PII handling & evaluation (`Recall@5`, `CER`, `field_f1`)

## Part E: Quick quiz
1. Recommended DPI for rendering scanned PDFs for OCR?
2. Metric measuring character-level OCR edit distance?
3. Scoring operator used by ColPali across query tokens and image patches?
4. Shared text–image embedding model family from OpenAI/Google?
5. What should happen when a VLM extraction fails `subtotal + tax == total`?
