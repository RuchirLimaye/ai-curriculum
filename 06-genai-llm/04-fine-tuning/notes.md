# 03 - Fine-Tuning & Model Adaptation: Notes

> **Prerequisites:** [01-llm-apis-and-prompting](../02-llm-apis-and-prompting/notes.md), [02-llm-serving](../03-llm-serving/notes.md), [02-data/06-datasets-and-quality](../../05-data-engineering/06-datasets-and-quality/notes.md) (DMP6 splits & leakage).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P06 - Fine-tune and serve an LLM](../../12-projects/P06-finetune-and-serve-llm/README.md)

## Contents
1. The decision ladder: when fine-tuning is justified
2. Always define a baseline first
3. Data preparation, deduplication & leakage checks
4. SFT: chat templates, packing & assistant-only loss masking
5. PEFT, LoRA & QLoRA mechanics
6. Preference optimisation (DPO, ORPO, GRPO)
7. Embedding & reranker fine-tuning
8. Evaluation, catastrophic forgetting & rollback
9. GPU memory sizing & hardware caveats

---

## 1. The decision ladder: when fine-tuning is justified

```mermaid
flowchart TD
    S[Problem] --> P{Better prompt / few-shot<br/>solves it?}
    P -->|yes| DONE1[Ship prompt]
    P -->|no| R{Missing / fresh<br/>knowledge?}
    R -->|yes| RAG[Add RAG]
    R -->|no| B{Consistent style, format,<br/>or domain skill gap?}
    B -->|yes| FT[SFT with LoRA / QLoRA]
    B -->|preferences| PO[DPO / ORPO / GRPO]
    B -->|latency / cost| D[Distill to smaller model + quantise]
```

- **Use Prompting** for rapid iteration and general tasks.
- **Use RAG** for private, changing, or citable facts—never fine-tune to memorize a fast-changing knowledge base.
- **Use Fine-Tuning** to teach **behavior, strict output format, domain tone/jargon, tool-use style**, or to **distill** a slow/expensive frontier model into a fast `7B–8B` model.

---

## 2. Always define a baseline first [Must]
Before touching GPUs or training data:
1. Build a locked, leak-free **evaluation set** (using [DMP6](../../05-data-engineering/06-datasets-and-quality/notes.md) practices).
2. Measure the **untouched base model** (with your best prompt/few-shots) on task accuracy, schema validity, latency, and cost.
3. Fine-tune **only** if the baseline fails your target metric and the gap is behavioral/formatting/domain-skill rather than missing facts.

---

## 3. Data preparation, deduplication & leakage checks [Must]
- **Quality over quantity:** 500–2,000 clean, verified examples consistently beat 50,000 noisy scraped examples.
- **Deduplication:** Remove exact and near-duplicate examples; duplicates cause memorization and distort validation loss.
- **Train/val separation & decontamination:** Never let prompts or user/ticket IDs from your evaluation/test set appear in training data (zero overlap / leakage).
- **Synthetic distillation:** Generate candidate training pairs with a stronger model, then filter strictly with deterministic validators (schema/unit tests) or human review.

---

## 4. SFT: chat templates, packing & assistant-only loss masking
- **Chat templates:** Always format training data with the exact tokenizer `apply_chat_template` used at inference (`<|im_start|>`, `[INST]`, etc.). A mismatched template causes silent garbage outputs.
- **Assistant-only loss masking:** Mask `system` and `user` tokens with `-100` in labels so cross-entropy loss is computed **only** on `assistant` response tokens—don't waste capacity training the model to predict user questions.
- **Sequence packing:** Concatenate short examples into fixed `max_seq_len` blocks (with attention-mask boundaries) for 2–3× faster training.

---

## 5. PEFT, LoRA & QLoRA mechanics [Should]
- **Full fine-tuning** updates 100% of weights (needs huge optimizer/gradient VRAM).
- **LoRA (Low-Rank Adaptation):** Freezes base weights $W \in \mathbb{R}^{d \times k}$ and trains small rank-$r$ matrices $A \in \mathbb{R}^{r \times k}, B \in \mathbb{R}^{d \times r}$ ($r \ll d$, e.g., $r = 8, 16, 32$), updating $W + \frac{\alpha}{r} BA$. Often trains `< 1–2%` of parameters!
- **QLoRA:** Loads the frozen base weights in **4-bit NormalFloat (NF4)** (`bitsandbytes`) while computing forward/backward in `bf16` through the LoRA adapters—letting a `7B–8B` model fine-tune on a single `16–24 GB` GPU.
- **Target modules:** Apply LoRA to all linear layers (`q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`), not just attention `q/v`.

---

## 6. Preference optimisation (DPO, ORPO, GRPO)
- **DPO / ORPO:** Train on `(prompt, chosen, rejected)` pairs without a separate reward model (simpler/more stable than PPO RLHF).
- **GRPO:** Group Relative Policy Optimization—uses verifiable reward functions (e.g., unit tests pass, math exact match) to train reasoning models.

---

## 7. Embedding & reranker fine-tuning
- Fine-tune bi-encoders (`sentence-transformers`) with **contrastive / MultipleNegativesRankingLoss** using `(query, positive_passage, hard_negative_passage)` triples to boost domain `Recall@k` when off-the-shelf embeddings miss domain jargon.

---

## 8. Evaluation, catastrophic forgetting & rollback [Must]
- **Task eval:** Compare fine-tuned adapter vs. untouched base model on the held-out test set.
- **Regression / catastrophic forgetting check:** Also run a small general/safety benchmark (`lm-eval-harness` or core refusal/format checks) to confirm the model didn't lose general instruction-following or safety boundaries.
- **Rollback:** Keep base weights immutable and serve LoRA adapters dynamically (vLLM multi-LoRA) or tag merged artifacts by version—rolling back is just switching the adapter tag.

---

## 9. GPU memory sizing & hardware caveats
- **QLoRA 7B–8B:** `~12–16 GB` VRAM with `bf16` + gradient checkpointing + small micro-batch (`1–2` with gradient accumulation).
- **Tooling:** Hugging Face `peft` + `trl`, `unsloth`, `axolotl`, `torchtune`.
- *Hardware caveat:* Actual QLoRA/PyTorch CUDA training requires a GPU and cannot run in this CPU-only environment; the lab in [mini-project/](mini-project/README.md) validates dataset hygiene, leakage checks, LoRA parameter math, assistant loss masking, and baseline-vs-candidate rollback gates in pure Python.

---

## Checklist
- [ ] Run and record an untouched base-model baseline before fine-tuning
- [ ] Check training vs. validation sets for duplicates and group/ID leakage
- [ ] Explain LoRA rank (`r`), `alpha`, `target_modules`, QLoRA NF4, and assistant-only loss masking
- [ ] Gate deployment on both task improvement and zero general/safety regression, with fast adapter rollback
