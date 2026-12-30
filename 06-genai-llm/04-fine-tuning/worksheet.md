# 03 - Fine-Tuning: Worksheet

Setup: Python 3.12+ (CPU-only, no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Give two problems where **RAG** is the right answer instead of fine-tuning, and two where **fine-tuning** is justified.
2. Why must you measure an **untouched baseline** before running a fine-tune?
3. Why is **assistant-only loss masking** (`-100` on system/user tokens) used during SFT?
4. What is the difference between **LoRA** and **QLoRA**, and how does QLoRA fit a `7B` fine-tune in `16 GB` VRAM?
5. What happens if your training pipeline uses a different chat template than your inference server (`vLLM`)?
6. What is **catastrophic forgetting**, and how do you catch it before shipping a fine-tuned model?
7. Why is serving LoRA adapters dynamically (or version-tagging adapters) great for **rollback**?

## Part B: Coding & Math
1. **LoRA parameter math:** A linear layer has shape `d=4096 × k=4096` (`16,777,216` params). With LoRA rank `r=16`, how many trainable parameters do matrices `A (r×k)` and `B (d×r)` add, and what percentage of the layer is that?
2. Implement `lora_param_count(d, k, r)` returning `(trainable_params, full_params)`.
3. Implement `build_assistant_loss_mask(tokens_with_roles)` returning `1` for `"assistant"` tokens and `0` (or `-100`) for `"system"`/`"user"` tokens.
4. Implement `check_split_hygiene(train_records, eval_records)` that detects both **duplicate texts** within train and **ID/text leakage** between train and eval.
5. Implement `should_promote_model(baseline_task, candidate_task, baseline_safety, candidate_safety, min_gain=0.03)` so a model is promoted *only* if task score improves by `>= min_gain` and safety/general score does not regress.

## Part C: Debug these
1. Your fine-tuned model scores `98%` on validation loss, yet on your held-out test set it performs worse than the base model. Inspection shows `train.jsonl` and `val.jsonl` shared near-identical synthetic paraphrases while `test.jsonl` used real customer tickets. What happened?
2. After SFT, your `8B` model outputs endless `assistant\n` tokens or repeats the user's question back verbatim. Name two likely bugs in data formatting/loss masking.
3. A company fine-tunes Llama-3 weekly on new HR policies so employees can ask policy questions, yet the bot still hallucinates outdated PTO numbers. Why was fine-tuning the wrong tool?
4. Your fine-tuned JSON extractor now gets `99%` on JSON extraction, but refuses or breaks on normal multi-turn Q&A. What happened and what check was missing?

## Part D: Design
Design a fine-tuning pipeline to distill a slow frontier model's SQL-generation skill into a fast `8B` open-weights model:
- Baseline & eval set construction
- Synthetic data generation + deterministic SQLite execution filtering
- Deduplication, leakage check, SFT/QLoRA config
- Promotion & rollback gate in CI

## Part E: Quick quiz
1. Value used in PyTorch CrossEntropyLoss to ignore masked system/user tokens?
2. 4-bit quantisation data type commonly used in QLoRA?
3. Preference optimisation method that skips training a separate reward model?
4. Should you fine-tune to inject daily-changing inventory prices?
5. What does `r` stand for in LoRA?
