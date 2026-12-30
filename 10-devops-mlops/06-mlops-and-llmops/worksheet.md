# 04 - MLOps & LLMOps: Worksheet

Setup: Python 3.12+ (no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Why is versioning only the model weights insufficient for an LLM/RAG system?
2. Compare **shadow deployment** vs **canary deployment**—when do you use each?
3. What is **data drift** vs **concept drift** in an AI system?
4. How does the **data flywheel** turn production incidents into permanent quality gains?

## Part B: Coding & Math
1. Implement `BundleRegistry` storing immutable `(model, prompt_version, index_version)` bundles and supporting instant rollback to the previous active version.
2. Implement `canary_should_rollback(baseline_err, canary_err, baseline_p95, canary_p95)` and `population_stability_index(expected_dist, actual_dist)`.

## Part C: Debug these
1. You rolled back a prompt update, yet answers are still wrong because the new `768`-dim index is still active against the old `384`-dim query embedder. What was missing in your release unit?
2. A canary prompt cuts latency by 40%, so it's promoted to 100%—and support tickets spike because `empty_retrieval_rate` doubled. What metric was missing from the canary gate?

## Part D: Design
Design the MLOps/LLMOps promotion and drift-monitoring loop for a document RAG system using MLflow/DVC + canary rollouts.

## Part E: Quick quiz
1. Tool for versioning large datasets alongside Git?
2. Rollout mode that mirrors live traffic without affecting user responses?
3. PSI threshold commonly indicating significant distribution drift?
4. What should happen when a canary exceeds the error or latency budget?
5. Open-source platform for experiment tracking + model registry?
