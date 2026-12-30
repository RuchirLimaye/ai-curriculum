# Quest 09: Vision-Language Models (CLIP, SigLIP, Patch Tokens & ColPali)

> **Chapter:** Computer Vision · **XP:** 120 · **Time:** ~3.5 hours  
> **Prerequisites:** `08-computer-vision/08-ocr-and-document-vision`, `06-genai-llm/01-llm-fundamentals`  
> **Sources:** `_sources/_converted/learnings/04_Computer_vision.md` §8 & Part 3 §4 (ViT/Multimodal), [notes.md](notes.md).

---

## 1. 🎯 The Hook: How Can a Model Classify Objects It Was Never Trained On?

Traditional classifiers are locked to fixed label IDs (`0..999`). **Vision-Language Models (VLMs)** like **CLIP** and **SigLIP** align images and text in a shared embedding space, enabling zero-shot classification from natural language prompts. Generative VLMs go further—projecting ViT patch tokens directly into an LLM so you can ask questions about charts, defects, and documents.

---

## 2. 🧠 Dual Encoders, Visual Tokens & Late Interaction

| Paradigm | Architecture | Training Objective | Best For |
|---|---|---|---|
| **CLIP** | Dual ViT + Text Encoder | Batch-wide InfoNCE Softmax contrastive loss | Zero-shot tagging, image-text retrieval |
| **SigLIP** | Dual ViT + Text Encoder | Pairwise Sigmoid BCE loss (no global all-gather) | Scaling to huge batch sizes |
| **Generative VLM** | ViT + Projector + LLM | Next-token cross-entropy conditioned on visual tokens | VQA, captioning, industrial event explanation |
| **ColPali** | VLM + Multi-vector MaxSim | Late interaction $\sum_i \max_j (q_i \cdot d_j)$ | Visual document / PDF RAG without brittle OCR |

### Visual Token Math
- For an image of size $H \times W$ and ViT patch size $P$:
  $$N_{\text{tokens}} = \left(\frac{H}{P}\right) \times \left(\frac{W}{P}\right)$$
- Example: A $336 \times 336$ image with $P = 14$ yields $(336 / 14)^2 = 24^2 = 576$ visual tokens.
- Dynamic high-res tiling (e.g., $2\times 2$ tiles + thumbnail = $5 \times 576 = 2{,}880$ tokens) preserves tiny text at the cost of quadratic LLM prefill compute and larger KV cache.

---

## 3. 🔨 Lab & Code Walkthrough

Explore [notes.md](notes.md), [worked-examples.md](worked-examples.md), and `code/`:
- Compute visual token budgets across resolutions and tiling grids.
- Compare single-vector cosine similarity (CLIP) against multi-vector `MaxSim` (ColPali).
- Run `tests/test_module.py` to verify token count & similarity math.

---

## 4. 💥 Break It!

1. **Feed a 4K Scanned Invoice Through 16 High-Res Tiles Unbudgeted:** $16 \times 576 = 9{,}216$ tokens per page! Watch LLM Time-To-First-Token (TTFT) and KV-cache VRAM explode.
2. **Use `CLIP` Single-Vector Pooling for Dense PDF Table Lookup:** Why does compressing 1,000 numbers into one 768-D vector lose fine-grained cell matching compared to ColPali `MaxSim`?
3. **Zero-Shot Prompt Without Domain Context:** Compare `"a photo of a defect"` vs. `"close-up industrial inspection photo of a scratched copper busbar"`.
