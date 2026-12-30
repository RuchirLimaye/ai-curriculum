# Fine-Tuning Hygiene & Promotion Gate Mini-Project

**Module:** 03-genai-llm / 03 Fine-Tuning | **Needs:** Python 3.12+ (CPU-only, zero external packages required; optional `pytest`, `peft`, `trl` in `requirements.txt`)

## Goal
Implement the pre-training and post-training engineering gates that make fine-tuning safe and reproducible: baseline-first decision rule, deduplication and train/eval leakage detection, assistant-only loss masking (`-100`), LoRA parameter sizing, and promotion/rollback checks against catastrophic forgetting.

## Files
| File | Purpose |
|---|---|
| `finetune_lab/pipeline.py` | `TrainingExample`, `should_finetune`, `audit_dataset`, `mask_assistant_labels`, `lora_param_summary`, `evaluate_promotion` |
| `finetune_lab/__main__.py` | Runnable CLI demo (`python3 -m finetune_lab demo`) |
| `tests/test_finetune.py` | 6 unit tests (decision rule, dedup/leakage, loss masking, LoRA math, promotion & rollback gate) |

## Run
```bash
cd 03-genai-llm/03-fine-tuning/mini-project
python3 -m finetune_lab demo
python3 -m unittest discover -s tests -v
```

## Hardware caveat
Actual QLoRA GPU training (`bitsandbytes` / `trl`) requires CUDA and is not executed in this CPU-only environment.
