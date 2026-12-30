# 04 - MLOps & LLMOps: Notes

> **Prerequisites:** [01-docker](../02-docker/notes.md), [02-cicd-iac-cloud](../03-cicd-iac-and-cloud/notes.md), [03-observability-and-cost](../05-observability-and-cost/notes.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P09 - MLOps & Observability](../../12-projects/P09-mlops-observability/README.md)

## Contents
1. The MLOps / LLMOps lifecycle
2. Version everything (prompts, models, embeddings, indexes, evals)
3. Experiment tracking & model registries (MLflow, DVC)
4. Canary, shadow & blue-green rollouts with auto-rollback
5. Drift detection & quality signals
6. The data flywheel (production failures -> golden evals)

---

## 1. The MLOps / LLMOps lifecycle [Must]

```mermaid
flowchart LR
    D[Data + Prompts] --> V[Version<br/>DVC / Git / Registry]
    V --> T[Train / Fine-tune / Index]
    T --> EV[Offline Eval Gate]
    EV --> R[(Registry: Staging -> Prod)]
    R --> DEP[Canary / Shadow Deploy]
    DEP --> MON[Monitor Drift & Quality]
    MON -->|failures| FB[Curate into Golden Eval]
    FB --> V
```

---

## 2. Version everything [Must]
In LLMOps, behavior depends on the **entire bundle**, not just model weights:
- `model_id` / adapter version
- `prompt_version` + `temperature` / `max_tokens`
- `chunker_version` + `embedding_model` + `index_alias`
- `eval_set_version`
Always log the full bundle ID on every trace so you can reproduce or roll back any release in seconds.

---

## 3. Experiment tracking & registries [Should]
- **MLflow / W&B:** Log parameters, metrics (`Recall@5`, `mAP@0.5`, `eval_loss`), and artifacts (adapters, ONNX files, confusion matrices).
- **DVC / lakeFS:** Version large datasets and training splits with content hashes alongside Git commits.
- **Promotion workflow:** `candidate` -> `staging` (passes offline eval gate) -> `production` (passes canary checks).

---

## 4. Canary, shadow & blue-green rollouts [Must]
- **Shadow deploy:** Send a copy of live traffic to the new model/prompt asynchronously without returning it to users—zero user risk, measures latency/cost/format on real inputs.
- **Canary rollout:** Route `5–10%` of live traffic to the candidate; **auto-rollback** to the previous version if error rate, `p95` latency, or sampled quality drops below SLO.

---

## 5. Drift & quality signals [Must]

| Signal | What it catches |
|---|---|
| **Input / embedding drift** (PSI / cosine centroid shift) | Users asking new topics or out-of-domain queries |
| **Retrieval health** | Rising `empty_retrieval_rate` or falling `top1_score` |
| **Vision drift** | Confidence histogram shift, blurrier/darker camera frames |
| **Output quality** | Sampled LLM-judge score drop or rising user thumbs-down |

---

## 6. The data flywheel
Harvest production failures (thumbs-down, empty retrievals, schema repair failures), redact PII, label them, and promote them into your frozen golden eval set so every fixed bug stays fixed forever.

---

## Checklist
- [ ] Track full AI release bundles (`model`, `prompt_version`, `embedding_model`, `index_version`)
- [ ] Implement canary evaluation with automatic rollback on metric/latency regression
- [ ] Compute a drift signal (e.g., confidence or score histogram shift / PSI)
- [ ] Close the data flywheel by converting production failures into regression eval cases
