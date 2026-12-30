# 02 - OCR, VLMs & Multimodal: Cheatsheet

## Routing rule (cheapest that works)
1. Digital text layer OK -> **Text-only** (`pypdf` / PyMuPDF).
2. Scanned text / tables -> **300 DPI + OCR + layout** (Docling / PaddleOCR).
3. Charts / diagrams / handwriting -> **VLM** + JSON schema + math checks.

## Metrics
- `CER = edit_distance(pred_chars, ref_chars) / len(ref_chars)`
- `WER = edit_distance(pred_words, ref_words) / len(ref_words)`
- `Field F1` for KIE (`invoice_no`, `date`, `total`) + cross-field checks (`subtotal + tax == total`).

## Multimodal retrieval
- **CLIP / SigLIP:** Global image-text vector.
- **ColPali / ColQwen:** Patch-level page-image vectors scored via **MaxSim** (skips OCR on chart-heavy PDFs).

## Cost & safety
- Cap image resolution (`~1024–1536px`) to control VLM tile token cost.
- Scrub PII from OCR text and blur sensitive regions in stored scans.
