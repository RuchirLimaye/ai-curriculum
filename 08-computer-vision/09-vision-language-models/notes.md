# 09 - Vision-Language Models — Notes

## 1. Problem Statement
Align visual patch embeddings with language models for zero-shot classification, visual grounding, and multimodal RAG.

## 2. Prerequisites
[08-ocr-and-document-vision](../08-ocr-and-document-vision/notes.md), [06-genai-llm/01-llm-fundamentals](../../06-genai-llm/01-llm-fundamentals/README.md)

## 3. Intuitive Explanation
CLIP/SigLIP train dual encoders via contrastive loss so matching image-text pairs have high cosine similarity. Modern VLMs project ViT patch tokens into an LLM embedding space.

## 4. Formal Definition
- **Patch token count:** $N = (H / P) \times (W / P)$ for patch size $P$.

## 5. Mathematical Derivation
A $336\times 336$ image with $P=14$ produces $(336/14)^2 = 24^2 = 576$ visual tokens per tile.

### Detailed Mechanics
1. **CLIP vs. SigLIP:** CLIP uses Softmax cross-entropy across the batch (requiring global all-gather); SigLIP uses pairwise Sigmoid binary cross-entropy, scaling better to huge batches.
2. **ColPali MaxSim:** Instead of pooling a document page into 1 vector, ColPali keeps per-patch vectors and sums $\max_{d \in \text{patches}} q_i \cdot d$ per query token.

## 6. Worked Examples
Dynamic high-res tiling splits a $1000\times 1000$ page into 4 tiles $\times 576 = 2304$ tokens.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Zero-shot defect/scene tagging, ColPali Late Interaction (`MaxSim`) document retrieval, VLM-based industrial event explanation.

## 9. Limitations & Failure Modes
High-resolution tiling explodes LLM prefill TTFT and KV-cache memory if unbudgeted.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Radford et al. (2021), *CLIP*; Zhai et al. (2023), *SigLIP*; Faysse et al. (2024), *ColPali*.
