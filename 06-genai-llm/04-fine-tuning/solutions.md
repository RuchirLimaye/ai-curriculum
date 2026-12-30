# 03 - Fine-Tuning: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **RAG vs fine-tuning:** Use **RAG** for daily-changing facts (inventory, policies) and citable private docs. Use **fine-tuning** for strict output formats/style/jargon or distilling a large model's behavior into a smaller faster model.
2. **Baseline first:** Without a baseline, you can't prove fine-tuning actually helped—or whether a better prompt/few-shot already solved the problem.
3. **Assistant-only loss masking:** Prevents the model from wasting gradient updates learning to predict user prompts/system instructions; focuses 100% of loss on generating the assistant's response.
4. **LoRA vs QLoRA:** LoRA freezes FP16/BF16 base weights and trains low-rank `A, B` matrices. QLoRA quantises the frozen base weights to **4-bit NF4** (~4 GB for 7B), leaving room for `bf16` activations, optimizer states, and gradients inside a 16 GB GPU.
5. **Chat template mismatch:** Special tokens (`<|im_start|>`, `<|eot_id|>`) won't match what the model expects, causing poor quality or runaway generation without stop tokens.
6. **Catastrophic forgetting:** Overfitting to a narrow task degrades general reasoning or safety refusals. Catch it by running a general/safety regression suite alongside the task eval.
7. **Adapter rollback:** Keeping base weights immutable and loading LoRA adapters by version tag lets you roll back instantly without redeploying 15+ GB base weights.

## Part B: Coding & Math
1. **LoRA math:** `A` = `16 * 4096 = 65,536`; `B` = `4096 * 16 = 65,536`; total trainable = `131,072` vs `16,777,216` full (`0.78125%`).
2–5. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **Data leakage / synthetic-real mismatch:** Paraphrases leaked across train/val (inflating val), while real test distribution differed. Deduplicate and group-split real data, and keep test strictly held out.
2. **Chat template / masking bugs:** (a) Mismatched chat template/missing EOS stop token, or (b) forgot to mask `user` tokens in loss so the model learned to echo the prompt.
3. **Wrong tool for mutable facts:** Knowledge updates belong in **RAG** (delete/upsert chunks), not weight updates.
4. **Catastrophic forgetting:** Missing general/safety regression suite in the promotion gate (and/or learning rate too high / too many epochs).

## Part D: Design
- **Baseline:** Evaluate untouched `8B` + frontier teacher on a locked 200-query SQLite execution eval set.
- **Data:** Generate synthetic `(schema, question, sql)` pairs with teacher, **keep only** pairs whose SQL executes cleanly and passes result checks; deduplicate and verify zero schema/question overlap with eval.
- **Train:** QLoRA (`r=16`, `alpha=32`, all linear layers, assistant-only loss mask, exact inference chat template).
- **Gate:** Promote adapter only if `exec_accuracy >= baseline + 0.05` AND general/safety refusal suite passes `>= 98%`.

## Part E: Quick quiz
1. `-100`.
2. `NF4` (4-bit NormalFloat).
3. `DPO` (or `ORPO`).
4. No — use RAG / database lookup.
5. Low-rank (`rank`).
