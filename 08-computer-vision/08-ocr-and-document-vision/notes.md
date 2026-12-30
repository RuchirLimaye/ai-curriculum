# 02 - OCR, Document AI, VLMs & Multimodal: Notes

> **Prerequisites:** [01-cv-fundamentals](../01-image-fundamentals/notes.md), [02-data/05-document-processing](../../05-data-engineering/05-document-processing/notes.md), [04-rag/01-rag-pipeline](../../07-rag/02-rag-pipeline/notes.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P05 - Multimodal Document RAG](../../12-projects/P05-multimodal-doc-rag/README.md)

## Contents
1. OCR & document understanding pipeline
2. Evaluating OCR & extraction (`CER`, `WER`, `field F1`)
3. Choosing: text-only vs. OCR+layout vs. VLM
4. Vision-Language Models (VLMs): cost, tiling & failure modes
5. Multimodal embeddings & retrieval (CLIP, ColPali / ColQwen)
6. Speech, video & image generation overview
7. Privacy & hardware caveats

---

## 1. OCR & document understanding pipeline [Should]

```mermaid
flowchart LR
    I[Scan / Image / PDF] --> PRE[Pre-process<br/>deskew, denoise, 300 DPI]
    PRE --> LAY[Layout detection<br/>text, table, figure, header]
    LAY --> OCR[Text recognition<br/>PaddleOCR / Tesseract / cloud]
    LAY --> TAB[Table structure]
    LAY --> FIG[Figure / chart via VLM]
    OCR --> KIE[Key information extraction<br/>LayoutLM / Donut / VLM + schema]
    TAB --> KIE
    FIG --> KIE
    KIE --> VAL[Validation + confidence + human review]
    VAL --> OUT[Structured JSON / RAG index]
```

- **Pre-processing:** Render scanned PDFs at **300 DPI** (72 DPI blurs small table digits), deskew tilted scans, and binarize/denoise when contrast is poor.
- **Options:**
  - *Classic pipeline:* Layout model + PaddleOCR/Tesseract + rule/LLM KIE. Fast, cheap, inspectable.
  - *OCR-free / Document models:* Donut, Florence-2, Docling (layout + table structure -> Markdown).
  - *Cloud managed:* AWS Textract, Azure Document Intelligence, Google Document AI (external credentials & data-egress rules apply).

---

## 2. Evaluating OCR & extraction [Must]
- **CER (Character Error Rate):** $\frac{\text{Levenshtein}(\text{pred\_chars}, \text{ref\_chars})}{\text{len}(\text{ref\_chars})}$. Ideal for OCR accuracy on IDs, dates, and amounts (`0.0` is perfect).
- **WER (Word Error Rate):** Word-level Levenshtein distance / reference word count.
- **Field-level F1:** For structured extraction (invoices, forms), grade exact/normalized match per field (`invoice_no`, `total`, `date`) rather than raw text similarity.
- **Business-rule validation:** Cross-check extracted totals (`subtotal + tax == total`) and route low-confidence or inconsistent extractions to **human review**.

---

## 3. Choosing: text-only vs. OCR+layout vs. VLM [Must]

| Page type | Recommended path | Why |
|---|---|---|
| Clean digital PDF (prose) | **Text-only** (`pypdf` / PyMuPDF) | Fastest, cheapest, zero OCR errors |
| Scanned text / multi-column / tables | **OCR + layout** (Docling / PaddleOCR) | Reconstructs reading order & table Markdown |
| Dense charts, diagrams, handwriting, complex forms | **VLM** (GPT-4o, Gemini, Qwen-VL) + schema | Reads visual layout, legends, and axes directly |

---

## 4. Vision-Language Models (VLMs) [Should]
- **Hosted:** GPT-4o family, Claude, Gemini (API key required; check data retention).
- **Open weights:** Qwen-VL, InternVL, PaliGemma, Florence-2, Pixtral, Molmo, LLaVA.
- **Cost & latency:** High-resolution images are split into **tiles** (often `500–1,500+` image tokens per page). Resize to the minimum readable resolution (`1024–1536px` long edge) rather than sending raw 4K scans.
- **Failure mode — hallucinated numbers:** VLMs can misread blurry digits (`8` vs `3`) and still output confident JSON. Always pair with deterministic math/checksum checks.

---

## 5. Multimodal embeddings & retrieval [Should]
- **CLIP / SigLIP:** Shared text–image embedding space for zero-shot image search and classification.
- **ColPali / ColQwen (late-interaction multi-vector):** Embeds **whole page images** into patch-level vectors and scores queries with **MaxSim** ($\sum_{q \in Q} \max_{p \in P} q \cdot p$). Skips brittle OCR/table parsing for chart-heavy PDFs, at the cost of larger multi-vector storage.

```mermaid
flowchart TB
    D[PDF pages] --> P1[Page images]
    D --> P2[Text + table Markdown]
    P1 --> E1[ColPali / CLIP]
    P2 --> E2[Text embedding]
    E1 --> V[(Hybrid / Multi-vector index)]
    E2 --> V
    Q[Query] --> V --> VL[VLM answers with page images + citations]
```

---

## 6. Speech, video & image generation overview [Nice]
- **Speech (ASR/TTS):** `faster-whisper` for local transcription with word/segment timestamps (for citations); WebRTC/Realtime APIs for low-latency voice.
- **Video:** Sample keyframes + transcribe audio -> pass frames + transcript to VLM.
- **Image generation:** `diffusers`, ControlNet, LoRA for style.

---

## 7. Privacy & hardware caveats
- **PII in images:** Text-only PII regexes do **not** scrub emails/IDs burned into scanned images or screenshots—redact/blur regions or scrub OCR text before indexing.
- *Hardware caveat:* Running VLMs, PaddleOCR, Whisper, or ColPali locally requires a GPU (or cloud API credentials); the lab in [mini-project/](mini-project/README.md) runs deterministic `CER`, `WER`, `field_f1`, page routing, and MaxSim page retrieval on CPU in pure Python.

---

## Checklist
- [ ] Compute `CER`, `WER`, and `field_f1` on extracted document fields
- [ ] Route PDF pages to text-only, OCR+layout, or VLM based on text density & visual flags
- [ ] Explain ColPali late-interaction MaxSim vs classic OCR + text RAG
- [ ] Add arithmetic/schema validation and human-review fallback for VLM extractions
