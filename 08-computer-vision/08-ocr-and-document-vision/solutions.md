# 02 - OCR, VLMs & Multimodal: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **300 DPI:** At 72 DPI, small fonts (8–10pt) and table decimals (`1.08` vs `1.03`) lose pixel detail, causing high OCR error rates.
2. **Classic OCR vs Docling vs VLM:** Classic OCR is cheapest/fastest for clean text scans; Docling/Donut excels at reading order + tables; VLMs handle charts, diagrams, and irregular handwriting best at higher token cost/latency.
3. **Field-level F1:** A single missed digit in `total` or `invoice_no` can have tiny `CER` across the whole page yet break downstream billing. Field F1 measures exact business-field accuracy.
4. **ColPali:** Embeds page images into patch vectors and scores with MaxSim—capturing charts/layouts directly without OCR, at the cost of storing many vectors per page instead of one.
5. **Image PII:** Text regexes don't inspect pixel buffers; emails/SSNs/faces inside screenshots or scans need OCR-text redaction or image blurring.

## Part B: Coding & Math
1. **CER:** `1 / 8 = 0.125` (`12.5%`).
2–5. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **Arithmetic mismatch (`100 + 10 != 180`):** Add cross-field business-rule validation (`abs(subtotal + tax - total) < 0.01`) and route mismatches to human review.
2. **4K image token cost:** VLMs tile high-res images into many patches. Downscale to `~1024–1536px` long edge before encoding.
3. **Garbled text layer:** Check alphabetic/printable character ratio (`needs_ocr` from DMP5), not just `len(text) > 0`.

## Part D: Design
- **Routing:** Digital clean pages -> text/Markdown; scanned/table pages -> 300 DPI + Docling/OCR; chart/figure pages -> VLM caption/JSON + ColPali page-image index.
- **Validation & citations:** Store `doc_id` + `page_no` on every chunk/page vector; verify arithmetic invariants on extracted fields.
- **Eval:** Measure `CER` on OCR pages, `field_f1` on invoices, and `Recall@5` on chart+text queries.

## Part E: Quick quiz
1. `300 DPI`.
2. `CER` (Character Error Rate).
3. `MaxSim`.
4. `CLIP` / `SigLIP`.
5. Flag low confidence / route to human review.
