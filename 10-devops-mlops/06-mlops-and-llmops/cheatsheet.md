# 04 - MLOps & LLMOps: Cheatsheet

## Version the whole bundle
`bundle = (model_version, prompt_version, chunker_version, embedding_model, index_version, eval_set_version)`

## Release ladder
`Offline eval gate -> Shadow (0% user impact) -> Canary (5–10% + auto-rollback) -> 100%`

## Drift signals
- **PSI (Population Stability Index):** `< 0.1` stable, `0.1–0.25` moderate shift, `> 0.25` significant drift.
- Watch `empty_retrieval_rate`, `confidence` histogram, `p95` latency, and thumbs-down rate.
