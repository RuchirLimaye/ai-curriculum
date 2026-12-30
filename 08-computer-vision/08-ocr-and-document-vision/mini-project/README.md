# Document AI, VLM Validation & ColPali Retrieval Mini-Project

**Module:** 05-vision / 02 OCR, VLMs & Multimodal | **Needs:** Python 3.12+ (CPU-only, zero external packages required; optional `pytest`, `pytesseract`, `docling` in `requirements.txt`)

## Goal
Implement and test the core Document AI engineering primitives on CPU: `CER`/`WER` OCR evaluation, `field_f1` for structured KIE, invoice arithmetic validation (`subtotal + tax == total`) with human-review flagging, page routing (`text` vs `ocr_layout` vs `vlm`), and ColPali-style late-interaction `MaxSim` page retrieval.

## Files
| File | Purpose |
|---|---|
| `docai_lab/pipeline.py` | `character_error_rate`, `word_error_rate`, `field_f1`, `validate_invoice`, `route_page`, `ColPaliPageIndex` |
| `docai_lab/__main__.py` | Runnable CLI demo (`python3 -m docai_lab demo`) |
| `tests/test_docai.py` | 6 unit tests (CER/WER, field F1, arithmetic validation, page routing, MaxSim retrieval) |

## Run
```bash
cd 05-vision/02-ocr-vlm-multimodal/mini-project
python3 -m docai_lab demo
python3 -m unittest discover -s tests -v
```
