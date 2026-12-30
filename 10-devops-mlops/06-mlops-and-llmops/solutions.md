# 04 - MLOps & LLMOps: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Bundle versioning:** Prompt wording, temperature, chunker, embedding model, and index version all change outputs; all must be versioned together.
2. **Shadow vs canary:** **Shadow** mirrors traffic to the candidate silently (zero user risk, checks latency/format). **Canary** serves real users on 5–10% traffic with auto-rollback.
3. **Data vs concept drift:** Data drift = input distribution changes (new doc types/topics). Concept drift = the mapping from input to correct answer changes (e.g., new tax/policy rules).
4. **Data flywheel:** Production failures -> PII-redacted -> labeled -> added to frozen golden eval set -> prevents future regressions.

## Part B: Coding & Math
See [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **Partial rollback:** Embedding model + index alias must be bundled/rolled back atomically as a single versioned release.
2. **Missing quality/retrieval gate:** Canary only checked latency; add `empty_retrieval_rate` and `citation_precision` to canary rollback checks.

## Part D: Design
- Version datasets in DVC, log prompts/models/evals in MLflow, gate PRs on offline golden eval, shadow-test on prod traffic, canary at 10% with auto-rollback, monitor PSI + retrieval health weekly.

## Part E: Quick quiz
1. `DVC` (or `lakeFS`).
2. Shadow deployment.
3. `> 0.25`.
4. Automatic rollback.
5. `MLflow`.
